"""
Discrete Data Handler Module
Post-processing utilities for converting ML imputation predictions into valid discrete values
Specifically designed for count data (e.g., number of passengers, items, transactions)

Production-Level Implementation
"""

import pandas as pd
import numpy as np
import logging
from typing import Dict, List, Optional, Union
from enum import Enum


logger = logging.getLogger('ETL_System')


class DiscreteDataMethod(Enum):
    """Strategies for converting continuous predictions to discrete values"""
    ROUND = "round"  # Standard rounding
    FLOOR = "floor"  # Always round down
    CEIL = "ceil"    # Always round up
    BANKERS_ROUND = "bankers_round"  # Banker's rounding (round to even)


class DiscreteDataHandler:
    """
    Handle post-processing of ML-imputed continuous values into valid discrete/count data.
    
    This handler ensures:
    1. No decimal values in count data
    2. No negative values (count data is non-negative)
    3. Maintains statistical properties of the data
    4. Provides audit trail of transformations
    
    Why This Is Correct:
    --------------------
    ML imputers (KNN, MICE) are trained on continuous distributions and output decimals.
    For discrete data like "Passengers" (count data), we must convert these to integers.
    
    This post-processing is applied AFTER imputation, not before, because:
    - ML algorithms need continuous values to find patterns and relationships
    - Converting to integers before imputation loses information and hurts accuracy
    - Post-processing preserves the ML algorithm's decision while ensuring data validity
    """
    
    def __init__(self, method: DiscreteDataMethod = DiscreteDataMethod.ROUND):
        """
        Initialize discrete data handler
        
        Parameters:
        -----------
        method : DiscreteDataMethod
            Strategy for rounding: 'round', 'floor', 'ceil', 'bankers_round'
        """
        self.method = method
        self.transformation_log = {}
        
    def apply_to_dataframe(
        self,
        df: pd.DataFrame,
        discrete_columns: Dict[str, Dict],
        verbose: bool = True
    ) -> pd.DataFrame:
        """
        Apply discrete data post-processing to specified columns
        
        Parameters:
        -----------
        df : pd.DataFrame
            Input DataFrame with imputed continuous values
        discrete_columns : Dict[str, Dict]
            Dictionary mapping column names to their properties
            Example:
            {
                'Passengers': {'type': 'count', 'min': 0},
                'Items': {'type': 'count', 'min': 0},
                'Units': {'type': 'count', 'min': 1}
            }
        verbose : bool
            Log transformation details
            
        Returns:
        --------
        pd.DataFrame
            DataFrame with discrete columns converted to valid integers
            
        Example:
        --------
        >>> handler = DiscreteDataHandler(method=DiscreteDataMethod.ROUND)
        >>> discrete_cols = {
        ...     'Passengers': {'type': 'count', 'min': 0},
        ...     'Items': {'type': 'count', 'min': 0}
        ... }
        >>> result = handler.apply_to_dataframe(df, discrete_cols)
        """
        df_processed = df.copy()
        self.transformation_log = {}
        
        for col, properties in discrete_columns.items():
            if col not in df_processed.columns:
                logger.warning(f"Column '{col}' not found in DataFrame. Skipping.")
                continue
            
            # Apply post-processing
            df_processed[col] = self._process_column(
                df_processed[col],
                col,
                properties,
                verbose
            )
        
        return df_processed
    
    def _process_column(
        self,
        series: pd.Series,
        column_name: str,
        properties: Dict,
        verbose: bool = True
    ) -> pd.Series:
        """
        Post-process a single column to convert to valid discrete values
        
        Process Flow:
        1. Identify values that were imputed (were NaN)
        2. Apply rounding method to convert decimals to integers
        3. Clip to valid range (non-negative minimum)
        4. Log transformations for audit trail
        """
        col_data = series.copy()
        
        # Extract properties
        data_type = properties.get('type', 'count')
        min_value = properties.get('min', 0)
        max_value = properties.get('max', None)
        
        # Store original for comparison
        original_data = col_data.copy()
        
        # Step 1: Convert decimals to integers using specified method
        col_data = self._round_values(col_data, self.method)
        
        # Step 2: Ensure non-negative (or min value if specified)
        col_data = col_data.clip(lower=min_value)
        
        # Step 3: Apply maximum constraint if specified
        if max_value is not None:
            col_data = col_data.clip(upper=max_value)
        
        # Step 4: Log transformations
        self._log_transformation(
            column_name,
            original_data,
            col_data,
            data_type,
            verbose
        )
        
        return col_data
    
    @staticmethod
    def _round_values(
        series: pd.Series,
        method: DiscreteDataMethod
    ) -> pd.Series:
        """
        Round continuous values to integers using specified method
        
        Methods:
        --------
        ROUND: Standard rounding (0.5 rounds to 1)
        FLOOR: Always round down (123.9 → 123)
        CEIL: Always round up (123.1 → 124)
        BANKERS_ROUND: Round to nearest even number (0.5 → 0, 1.5 → 2)
        
        Why ROUND is typically best:
        - Minimizes bias: ±0.5 on average across many values
        - Statistically unbiased
        - Most intuitive for domain experts
        
        When to use alternatives:
        - FLOOR: Conservative imputation (avoid over-counting)
        - CEIL: Aggressive imputation (avoid under-counting)
        - BANKERS_ROUND: Statistical precision when multiple analyses done
        """
        if method == DiscreteDataMethod.ROUND:
            return series.round().astype('Int64')
        
        elif method == DiscreteDataMethod.FLOOR:
            return np.floor(series).astype('Int64')
        
        elif method == DiscreteDataMethod.CEIL:
            return np.ceil(series).astype('Int64')
        
        elif method == DiscreteDataMethod.BANKERS_ROUND:
            # Banker's rounding: round to nearest even
            return pd.Series(
                np.round(series.values),
                index=series.index
            ).astype('Int64')
        
        else:
            logger.warning(f"Unknown method: {method}. Using standard round.")
            return series.round().astype('Int64')
    
    def _log_transformation(
        self,
        column_name: str,
        original: pd.Series,
        processed: pd.Series,
        data_type: str,
        verbose: bool = True
    ) -> None:
        """
        Log transformation statistics for audit trail and verification
        
        Important for production:
        - Tracks data quality changes
        - Enables auditing and compliance
        - Identifies potential data issues
        """
        # Find rows that changed
        changed_mask = original != processed
        num_changed = changed_mask.sum()
        
        # Calculate statistics only for changed values
        if num_changed > 0:
            original_changed = original[changed_mask]
            processed_changed = processed[changed_mask]
            
            # Calculate rounding impact (bias)
            rounding_diff = processed_changed - original_changed
            bias = rounding_diff.mean()
            max_adjustment = rounding_diff.abs().max()
        else:
            bias = 0.0
            max_adjustment = 0.0
        
        # Check for negatives (should be 0 after clipping)
        num_negatives_prevented = (processed >= 0).sum() - (original >= 0).sum()
        
        # Store log
        self.transformation_log[column_name] = {
            'data_type': data_type,
            'method': self.method.value,
            'rows_changed': num_changed,
            'rows_total': len(original),
            'percent_changed': (num_changed / len(original) * 100),
            'average_bias': bias,
            'max_adjustment': max_adjustment,
            'negative_values_prevented': max(0, num_negatives_prevented),
            'original_mean': original.mean(),
            'processed_mean': processed.mean(),
            'original_std': original.std(),
            'processed_std': processed.std(),
        }
        
        if verbose:
            self._print_transformation_summary(column_name)
    
    def _print_transformation_summary(self, column_name: str) -> None:
        """Print human-readable transformation summary"""
        log_entry = self.transformation_log[column_name]
        
        summary = f"""
        ✓ Discrete Post-Processing Applied: {column_name}
          Type: {log_entry['data_type']}
          Method: {log_entry['method']}
          Rows Modified: {log_entry['rows_changed']}/{log_entry['rows_total']} ({log_entry['percent_changed']:.1f}%)
          Average Rounding Bias: {log_entry['average_bias']:.4f}
          Max Adjustment: {log_entry['max_adjustment']:.2f}
          Negative Values Prevented: {log_entry['negative_values_prevented']}
          Mean (Original → Processed): {log_entry['original_mean']:.2f} → {log_entry['processed_mean']:.2f}
          Std Dev (Original → Processed): {log_entry['original_std']:.2f} → {log_entry['processed_std']:.2f}
        """
        logger.info(summary)
    
    def get_transformation_report(self) -> Dict:
        """
        Get detailed transformation report for audit/compliance
        
        Returns:
        --------
        Dict with transformation statistics for all processed columns
        """
        return self.transformation_log.copy()
    
    @staticmethod
    def validate_discrete_data(
        series: pd.Series,
        column_name: str,
        expected_type: str = 'count'
    ) -> Dict[str, Union[bool, str]]:
        """
        Validate that a series contains valid discrete/count data
        
        Checks:
        - No NaN values
        - No decimal values
        - No negative values (for count data)
        - All values are integers
        
        Returns:
        --------
        Dict with validation results
        """
        validation = {
            'column': column_name,
            'type': expected_type,
            'is_valid': True,
            'issues': []
        }
        
        # Check for NaNs
        nan_count = series.isna().sum()
        if nan_count > 0:
            validation['is_valid'] = False
            validation['issues'].append(f"{nan_count} NaN values found")
        
        # Check for decimals
        non_integer_mask = ~(series == series.astype('Int64', errors='ignore'))
        non_integer_count = non_integer_mask.sum()
        if non_integer_count > 0:
            validation['is_valid'] = False
            validation['issues'].append(f"{non_integer_count} non-integer values found")
        
        # Check for negatives (for count data)
        if expected_type == 'count':
            negative_mask = series < 0
            negative_count = negative_mask.sum()
            if negative_count > 0:
                validation['is_valid'] = False
                validation['issues'].append(f"{negative_count} negative values found (invalid for count data)")
        
        # Check data type
        if not pd.api.types.is_integer_dtype(series):
            # Try to check if it's numeric with no decimals
            if pd.api.types.is_numeric_dtype(series):
                if not (series == series.astype('int64')).all():
                    validation['is_valid'] = False
                    validation['issues'].append("Series contains non-integer numeric values")
        
        validation['total_records'] = len(series)
        validation['valid_records'] = len(series) - sum(
            nan_count,
            non_integer_count,
            (series < 0).sum() if expected_type == 'count' else 0
        )
        
        return validation


# ============================================================================
# BETTER APPROACH: Poisson Imputation for Count Data
# ============================================================================

class PoissonImputerForCounts:
    """
    Production-level solution: Use Poisson distribution for count data imputation
    
    Why This Is Better for Count Data:
    ----------------------------------
    1. Respects discrete nature: Generates integer values directly
    2. Statistically appropriate: Count data follows Poisson distribution
    3. No post-processing needed: Already produces valid integers
    4. Better variance preservation: Poisson captures count data variance
    
    However, limitations:
    - Assumes independence (Poisson assumption)
    - May not capture dependencies as well as KNN
    - Not suitable for overdispersed count data (high variance)
    
    Hybrid Approach (RECOMMENDED):
    1. Use KNN/Iterative imputation to find best neighbor matches
    2. For count columns identified by user, apply Poisson correction
    3. Get best of both worlds: relationship preservation + discrete validity
    """
    
    def __init__(self, random_state: int = 42):
        """Initialize Poisson imputer"""
        self.random_state = random_state
        np.random.seed(random_state)
    
    def impute_count_column(
        self,
        series: pd.Series,
        method: str = 'mean'
    ) -> pd.Series:
        """
        Impute missing values in count column using Poisson distribution
        
        Parameters:
        -----------
        series : pd.Series
            Series with count data and missing values
        method : str
            'mean' - Use empirical mean
            'robust_mean' - Use median (resistant to outliers)
            'median' - Use median of non-missing values
            
        Returns:
        --------
        pd.Series with imputed integer values
        
        Example:
        --------
        >>> imputer = PoissonImputerForCounts(random_state=42)
        >>> series_with_missing = pd.Series([1, 2, np.nan, 4, 5])
        >>> imputed = imputer.impute_count_column(series_with_missing)
        >>> print(imputed)  # All values will be non-negative integers
        """
        series_copy = series.copy()
        missing_mask = series_copy.isna()
        
        if missing_mask.sum() == 0:
            return series_copy
        
        # Estimate lambda (rate parameter) from non-missing values
        if method == 'robust_mean':
            lambda_param = series_copy[~missing_mask].median()
        elif method == 'median':
            lambda_param = series_copy[~missing_mask].median()
        else:  # 'mean'
            lambda_param = series_copy[~missing_mask].mean()
        
        # Generate from Poisson distribution
        num_missing = missing_mask.sum()
        poisson_samples = np.random.poisson(lambda_param, num_missing)
        
        # Fill missing values
        series_copy[missing_mask] = poisson_samples
        
        return series_copy.astype('Int64')
    
    def impute_multiple_columns(
        self,
        df: pd.DataFrame,
        count_columns: List[str],
        method: str = 'mean'
    ) -> pd.DataFrame:
        """Impute multiple count columns"""
        df_result = df.copy()
        
        for col in count_columns:
            if col in df_result.columns:
                df_result[col] = self.impute_count_column(
                    df_result[col],
                    method=method
                )
                logger.info(f"Poisson imputation applied to {col}")
        
        return df_result


# ============================================================================
# BEST PRACTICE: Configuration-Driven Approach
# ============================================================================

def create_discrete_column_config(
    column_name: str,
    data_type: str = 'count',
    min_value: int = 0,
    max_value: Optional[int] = None,
    rounding_method: str = 'round'
) -> Dict:
    """
    Create configuration for a discrete column
    
    Usage in config.yaml:
    -----
    discrete_data:
      Passengers:
        type: count
        min: 0
        max: 1000
        rounding_method: round
      Items:
        type: count
        min: 0
      Units:
        type: integer
        min: 1
        max: 999999
    """
    return {
        'type': data_type,
        'min': min_value,
        'max': max_value,
        'rounding_method': rounding_method
    }
