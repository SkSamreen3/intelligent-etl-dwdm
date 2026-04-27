"""
Missing Value Handler Module
Intelligent missing value imputation using machine learning
Includes post-processing for discrete/count data
"""

import pandas as pd
import numpy as np
import logging
from typing import Dict, Optional, Tuple, List
from sklearn.impute import KNNImputer, SimpleImputer
from sklearn.experimental import enable_iterative_imputer
from sklearn.impute import IterativeImputer

# Import discrete data handler for post-processing
from src.discrete_data_handler import DiscreteDataHandler, DiscreteDataMethod

logger = logging.getLogger('ETL_System')


class MissingValueHandler:
    """Handle missing values intelligently using ML"""
    
    def __init__(self, method: str = 'knn', knn_neighbors: int = 5, 
                 fill_threshold: float = 0.5, discrete_columns: Dict = None):
        """
        Initialize missing value handler with support for discrete/count data
        
        Parameters:
        -----------
        method : str
            'knn' - K-Nearest Neighbors
            'iterative' - Iterative Imputation (MICE)
            'simple' - Simple mean/median/mode
        knn_neighbors : int
            Number of neighbors for KNN
        fill_threshold : float
            Only fill if missing % < threshold
        discrete_columns : Dict
            Configuration for discrete/count columns
            Example:
            {
                'Passengers': {'type': 'count', 'min': 0, 'rounding_method': 'round'},
                'Items': {'type': 'count', 'min': 0},
            }
        """
        self.method = method
        self.knn_neighbors = knn_neighbors
        self.fill_threshold = fill_threshold
        self.discrete_columns = discrete_columns or {}
        self.imputers = {}
        self.missing_stats = {}
        # Columns that were label-encoded for ML imputation (must NOT be rescaled later)
        self.label_encoded_cols: list = []
        
        # Initialize discrete data handler if discrete columns are specified
        if self.discrete_columns:
            rounding_method = list(self.discrete_columns.values())[0].get(
                'rounding_method', 'round'
            ) if self.discrete_columns else 'round'
            self.discrete_handler = DiscreteDataHandler(
                method=DiscreteDataMethod(rounding_method)
            )
            logger.info(f"Discrete data post-processing enabled for {len(self.discrete_columns)} columns")
        else:
            self.discrete_handler = None
    
    def analyze_missing_values(self, df: pd.DataFrame) -> Dict:
        """Analyze missing value patterns"""
        missing_analysis = {}
        
        for col in df.columns:
            missing_count = df[col].isna().sum()
            missing_percent = missing_count / len(df) * 100
            
            missing_analysis[col] = {
                'missing_count': missing_count,
                'missing_percent': missing_percent,
                'should_fill': missing_percent < (self.fill_threshold * 100),
                'fillable': missing_count > 0
            }
        
        self.missing_stats = missing_analysis
        
        # Log analysis
        cols_to_fill = [col for col, stats in missing_analysis.items() 
                       if stats['fillable'] and stats['should_fill']]
        cols_to_drop = [col for col, stats in missing_analysis.items() 
                       if stats['fillable'] and not stats['should_fill']]
        
        logger.info(f"Columns to impute: {len(cols_to_fill)}")
        logger.info(f"Columns to drop: {len(cols_to_drop)}")
        
        return missing_analysis
    
    def handle_missing_values(self, df: pd.DataFrame, strategy: str = 'auto') -> pd.DataFrame:
        """
        Handle missing values in DataFrame with post-processing for discrete data
        
        Parameters:
        -----------
        df : pd.DataFrame
            Input DataFrame
        strategy : str
            'auto' - Choose best strategy
            'knn' - KNN imputation
            'iterative' - MICE imputation
            'drop' - Drop rows with missing
            'simple' - Simple imputation
        
        Returns:
        --------
        pd.DataFrame
            DataFrame with:
            1. Handled missing values via ML imputation
            2. Discrete columns converted to valid integers (if configured)
        """
        df_processed = df.copy()

        # ── STEP 0: Detect "effectively integer" columns BEFORE imputation ──────
        #
        # ROOT CAUSE of decimal values:
        #   pandas reads CSV → if a column like 'balcony' has ANY missing value,
        #   pandas silently promotes it from int → float64 (because NaN is a float).
        #   So select_dtypes(include=['int64']) finds NOTHING — the column is already
        #   float64 before we touch it.
        #
        # CORRECT DETECTION:
        #   A float64 column where every non-null value is already a whole number
        #   (e.g., 1.0, 2.0, 3.0) was originally an integer column promoted by pandas.
        #   We must detect these and round them back after imputation.
        #
        original_int_cols = []
        for col in df_processed.columns:
            s = df_processed[col]
            # Explicitly integer dtype — straightforward
            if pd.api.types.is_integer_dtype(s):
                original_int_cols.append(col)
            # Float dtype BUT all non-null values are whole numbers → was originally int
            elif pd.api.types.is_float_dtype(s):
                non_null = s.dropna()
                if len(non_null) > 0 and (non_null == non_null.round(0)).all():
                    original_int_cols.append(col)

        logger.info(f"Effectively-integer columns detected (will round after imputation): {original_int_cols}")

        # Analyze missing values
        self.analyze_missing_values(df_processed)
        
        # Choose strategy
        if strategy == 'auto':
            strategy = self._choose_best_strategy(df_processed)
        
        logger.info(f"Using imputation strategy: {strategy}")
        
        # Get columns to fill
        cols_to_fill = [col for col, stats in self.missing_stats.items() 
                       if stats['should_fill'] and stats['fillable']]
        
        if not cols_to_fill:
            logger.info("No columns need imputation")
            return df_processed
        
        # Apply strategy
        if strategy == 'knn':
            df_processed = self._impute_knn(df_processed, cols_to_fill)
        elif strategy == 'iterative':
            df_processed = self._impute_iterative(df_processed, cols_to_fill)
        elif strategy == 'drop':
            df_processed = self._impute_drop(df_processed, cols_to_fill)
        else:  # 'simple'
            df_processed = self._impute_simple(df_processed, cols_to_fill)

        # ── STEP A: Restore integer dtype for columns that were integers ────────
        # KNN/Iterative return numpy float arrays. Round back and cast to Int64
        # (nullable integer — handles any residual NaN gracefully).
        for col in original_int_cols:
            if col in df_processed.columns:
                df_processed[col] = (
                    df_processed[col]
                    .round(0)           # nearest whole number
                    .clip(lower=0)      # count data cannot be negative
                    .astype('Int64')    # nullable integer (handles NaN safely)
                )
        logger.info(f"Restored integer dtype for {len(original_int_cols)} columns: {original_int_cols}")

        # ====================================================================
        # PRODUCTION-LEVEL POST-PROCESSING: Apply discrete data correction
        # ====================================================================
        if self.discrete_columns and self.discrete_handler:
            logger.info("=" * 70)
            logger.info("DISCRETE DATA POST-PROCESSING: Converting ML decimals to valid integers")
            logger.info("=" * 70)
            
            df_processed = self.discrete_handler.apply_to_dataframe(
                df_processed,
                self.discrete_columns,
                verbose=True
            )
            
            # Log detailed transformation report
            report = self.discrete_handler.get_transformation_report()
            self._log_discrete_transformation_report(report)
        
        return df_processed
    
    def _log_discrete_transformation_report(self, report: Dict) -> None:
        """Log detailed discrete data transformation report"""
        logger.info("\n" + "=" * 70)
        logger.info("DISCRETE DATA TRANSFORMATION SUMMARY")
        logger.info("=" * 70)
        
        for column, stats in report.items():
            logger.info(f"\nColumn: {column}")
            logger.info(f"  Type: {stats['data_type']}")
            logger.info(f"  Rounding Method: {stats['method']}")
            logger.info(f"  Records Modified: {stats['rows_changed']}/{stats['rows_total']} " 
                       f"({stats['percent_changed']:.1f}%)")
            logger.info(f"  Average Rounding Bias: {stats['average_bias']:.6f}")
            logger.info(f"  Max Adjustment: {stats['max_adjustment']:.2f}")
            logger.info(f"  Negative Values Prevented: {stats['negative_values_prevented']}")
            logger.info(f"  Mean Change: {stats['original_mean']:.4f} → {stats['processed_mean']:.4f}")
            logger.info(f"  Std Dev Change: {stats['original_std']:.4f} → {stats['processed_std']:.4f}")
        
        logger.info("=" * 70)
    
    def _choose_best_strategy(self, df: pd.DataFrame) -> str:
        """Choose best imputation strategy based on data characteristics"""
        missing_ratio = df.isna().sum().sum() / (len(df) * len(df.columns))
        numeric_ratio = len(df.select_dtypes(include=[np.number]).columns) / len(df.columns)
        
        if missing_ratio < 0.1 and numeric_ratio > 0.7:
            return 'knn'  # Good for numeric data with low missing %
        elif missing_ratio < 0.3:
            return 'iterative'  # Better for moderate missing
        else:
            return 'drop'  # High missing ratio - better to drop
    
    def _impute_knn(self, df: pd.DataFrame, cols_to_fill: list) -> pd.DataFrame:
        """
        KNN-based imputation.

        BUG FIX: pd.DataFrame(numpy_array) resets the index to 0,1,2…
        If the incoming df has a non-contiguous index (e.g. after drop_duplicates),
        row positions no longer map to index labels and all later joins silently
        misalign data.  We now rebuild the DataFrame with the original index.
        """
        df_numeric = df.copy()
        original_index = df_numeric.index          # <-- preserve before any reset
        
        # Encode categorical columns temporarily
        categorical_cols = df_numeric.select_dtypes(include=['object']).columns.tolist()
        encodings = {}
        
        for col in categorical_cols:
            unique_vals = df_numeric[col].dropna().unique()
            encoding = {val: idx for idx, val in enumerate(unique_vals)}
            df_numeric[col] = df_numeric[col].map(encoding)
            encodings[col] = encoding
        
        # Track which cols were encoded so normalizer can skip them
        self.label_encoded_cols = categorical_cols
        
        try:
            imputer = KNNImputer(n_neighbors=self.knn_neighbors, weights='distance')
            imputed_data = imputer.fit_transform(df_numeric)
            # Preserve original index!
            df_imputed = pd.DataFrame(imputed_data, columns=df_numeric.columns,
                                      index=original_index)
            
            # Decode categorical columns back
            for col in categorical_cols:
                reverse_encoding = {v: k for k, v in encodings[col].items()}
                df_imputed[col] = df_imputed[col].round().map(reverse_encoding)
            
            logger.info("KNN imputation completed successfully")
            return df_imputed
        
        except Exception as e:
            logger.warning(f"KNN imputation failed: {e}. Falling back to simple imputation")
            return self._impute_simple(df, cols_to_fill)
    
    def _impute_iterative(self, df: pd.DataFrame, cols_to_fill: list) -> pd.DataFrame:
        """
        Iterative imputation (MICE).

        BUG FIX: Same index-reset bug as KNN — fixed by passing original_index.
        """
        df_numeric = df.copy()
        original_index = df_numeric.index          # <-- preserve before any reset
        
        # Encode categorical columns
        categorical_cols = df_numeric.select_dtypes(include=['object']).columns.tolist()
        encodings = {}
        
        for col in categorical_cols:
            unique_vals = df_numeric[col].dropna().unique()
            encoding = {val: idx for idx, val in enumerate(unique_vals)}
            df_numeric[col] = df_numeric[col].map(encoding)
            encodings[col] = encoding
        
        self.label_encoded_cols = categorical_cols
        
        try:
            imputer = IterativeImputer(max_iter=10, random_state=42)
            imputed_data = imputer.fit_transform(df_numeric)
            # Preserve original index!
            df_imputed = pd.DataFrame(imputed_data, columns=df_numeric.columns,
                                      index=original_index)
            
            # Decode categorical columns
            for col in categorical_cols:
                reverse_encoding = {v: k for k, v in encodings[col].items()}
                df_imputed[col] = df_imputed[col].round().map(reverse_encoding)
            
            logger.info("Iterative imputation completed successfully")
            return df_imputed
        
        except Exception as e:
            logger.warning(f"Iterative imputation failed: {e}. Falling back to simple imputation")
            return self._impute_simple(df, cols_to_fill)
    
    def _impute_simple(self, df: pd.DataFrame, cols_to_fill: List[str]) -> pd.DataFrame:
        """
        Simple imputation (mean/median for numeric, mode for categorical)
        
        Fast but less accurate than ML methods
        """
        df_imputed = df.copy()
        
        for col in cols_to_fill:
            if pd.api.types.is_numeric_dtype(df_imputed[col]):
                # Use median for numeric (more robust to outliers)
                original_is_int = pd.api.types.is_integer_dtype(df_imputed[col])
                median_val = df_imputed[col].median()
                # If the column was originally integer, round the fill value too
                if original_is_int:
                    median_val = round(median_val)
                df_imputed[col] = df_imputed[col].fillna(median_val)
                logger.debug(f"Filled {col} with median: {median_val}")
            else:
                # Use mode for categorical
                mode_val = df_imputed[col].mode()
                if len(mode_val) > 0:
                    df_imputed[col].fillna(mode_val[0], inplace=True)
                    logger.debug(f"Filled {col} with mode: {mode_val[0]}")
        
        logger.info("Simple imputation completed")
        return df_imputed
    
    def _impute_drop(self, df: pd.DataFrame, cols_to_fill: List[str]) -> pd.DataFrame:
        """Drop rows with missing values"""
        original_len = len(df)
        df_cleaned = df.dropna(subset=cols_to_fill)
        dropped = original_len - len(df_cleaned)
        
        logger.info(f"Dropped {dropped} rows ({dropped/original_len*100:.2f}%) with missing values")
        
        return df_cleaned
    
    def get_missing_value_report(self) -> Dict:
        """Get report on missing value handling"""
        if not self.missing_stats:
            return {}
        
        report = {
            'total_missing_cells': sum(stats['missing_count'] for stats in self.missing_stats.values()),
            'columns_with_missing': len([s for s in self.missing_stats.values() if s['fillable']]),
            'columns_imputed': len([s for s in self.missing_stats.values() 
                                   if s['fillable'] and s['should_fill']]),
            'columns_dropped': len([s for s in self.missing_stats.values() 
                                   if s['fillable'] and not s['should_fill']]),
            'detailed_stats': self.missing_stats
        }
        
        return report


if __name__ == '__main__':
    print("Missing Value Handler module loaded successfully!")
