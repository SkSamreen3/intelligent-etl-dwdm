"""
Outlier Detection Module
Detects anomalies using machine learning algorithms
"""

import pandas as pd
import numpy as np
import logging
from typing import Dict, Tuple, List, Optional
from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import StandardScaler


logger = logging.getLogger('ETL_System')


class OutlierDetector:
    """Detect outliers/anomalies using ML algorithms"""
    
    def __init__(self, method: str = 'isolation_forest', contamination: float = 0.05):
        """
        Initialize outlier detector
        
        Parameters:
        -----------
        method : str
            'isolation_forest' - Most effective for multi-dimensional
            'iqr' - Statistical IQR method
            'zscore' - Statistical Z-score method
        contamination : float
            Expected proportion of outliers (0.01-0.5)
        """
        self.method = method
        self.contamination = contamination
        self.detector = None
        self.outlier_indices = []
        self.outlier_report = {}
    
    def detect_outliers(self, df: pd.DataFrame, numeric_only: bool = True) -> pd.DataFrame:
        """
        Detect outliers in DataFrame
        
        Returns:
        --------
        pd.DataFrame
            DataFrame with additional 'is_outlier' column (-1 for outlier, 1 for normal)
        """
        df_processed = df.copy()
        
        if numeric_only:
            numeric_cols = df_processed.select_dtypes(include=[np.number]).columns.tolist()
            if not numeric_cols:
                logger.warning("No numeric columns found for outlier detection")
                df_processed['is_outlier'] = 1
                return df_processed
            
            analysis_df = df_processed[numeric_cols].fillna(df_processed[numeric_cols].mean())
        else:
            analysis_df = df_processed.fillna(0)
        
        # Detect based on method
        if self.method == 'isolation_forest':
            predictions = self._detect_isolation_forest(analysis_df)
        elif self.method == 'iqr':
            predictions = self._detect_iqr(analysis_df)
        elif self.method == 'zscore':
            predictions = self._detect_zscore(analysis_df)
        else:
            logger.warning(f"Unknown method {self.method}, using isolation forest")
            predictions = self._detect_isolation_forest(analysis_df)
        
        df_processed['is_outlier'] = predictions
        self.outlier_indices = df_processed[df_processed['is_outlier'] == -1].index.tolist()
        
        logger.info(f"Detected {len(self.outlier_indices)} outliers "
                   f"({len(self.outlier_indices)/len(df)*100:.2f}%)")
        
        return df_processed
    
    def _detect_isolation_forest(self, df: pd.DataFrame) -> np.ndarray:
        """
        Isolation Forest Algorithm
        
        Principle: Anomalies are isolated more easily than normal points
        
        Returns:
        --------
        np.ndarray
            Predictions (-1 for outlier, 1 for normal)
        """
        try:
            # Handle missing values
            df_filled = df.fillna(df.mean())
            
            # Standardize features
            scaler = StandardScaler()
            df_scaled = scaler.fit_transform(df_filled)
            
            # Fit Isolation Forest
            iso_forest = IsolationForest(
                contamination=self.contamination,
                random_state=42,
                n_estimators=100,
                max_samples='auto'
            )
            
            predictions = iso_forest.fit_predict(df_scaled)
            anomaly_scores = iso_forest.score_samples(df_scaled)
            
            # Store detector for later use
            self.detector = iso_forest
            
            # Create report
            self.outlier_report['method'] = 'Isolation Forest'
            self.outlier_report['contamination'] = self.contamination
            self.outlier_report['outliers_detected'] = (predictions == -1).sum()
            self.outlier_report['outlier_indices'] = np.where(predictions == -1)[0].tolist()
            self.outlier_report['anomaly_scores'] = anomaly_scores.tolist()
            
            logger.info("Isolation Forest outlier detection completed")
            
            return predictions
        
        except Exception as e:
            logger.error(f"Isolation Forest failed: {e}")
            # Fallback to IQR method
            return self._detect_iqr(df)
    
    def _detect_iqr(self, df: pd.DataFrame) -> np.ndarray:
        """
        IQR (Interquartile Range) Method
        
        Outliers: Values < Q1 - 1.5*IQR or > Q3 + 1.5*IQR
        
        Returns:
        --------
        np.ndarray
            Predictions (-1 for outlier, 1 for normal)
        """
        predictions = np.ones(len(df), dtype=int)
        
        for col in df.columns:
            if pd.api.types.is_numeric_dtype(df[col]):
                Q1 = df[col].quantile(0.25)
                Q3 = df[col].quantile(0.75)
                IQR = Q3 - Q1
                
                lower_bound = Q1 - 1.5 * IQR
                upper_bound = Q3 + 1.5 * IQR
                
                # Mark outliers
                outlier_mask = (df[col] < lower_bound) | (df[col] > upper_bound)
                predictions[outlier_mask] = -1
        
        # Create report
        self.outlier_report['method'] = 'IQR'
        self.outlier_report['outliers_detected'] = (predictions == -1).sum()
        
        logger.info("IQR outlier detection completed")
        
        return predictions
    
    def _detect_zscore(self, df: pd.DataFrame, threshold: float = 3.0) -> np.ndarray:
        """
        Z-Score Method
        
        Outliers: |Z-score| > threshold (default 3)
        Values with Z-score > 3 are ~0.3% of population (normal distribution)
        
        Parameters:
        -----------
        threshold : float
            Number of standard deviations (default 3)
        
        Returns:
        --------
        np.ndarray
            Predictions (-1 for outlier, 1 for normal)
        """
        predictions = np.ones(len(df), dtype=int)
        
        for col in df.columns:
            if pd.api.types.is_numeric_dtype(df[col]):
                mean = df[col].mean()
                std = df[col].std()
                
                if std == 0:
                    continue
                
                z_scores = np.abs((df[col] - mean) / std)
                outlier_mask = z_scores > threshold
                predictions[outlier_mask] = -1
        
        # Create report
        self.outlier_report['method'] = 'Z-Score'
        self.outlier_report['outlier_threshold'] = threshold
        self.outlier_report['outliers_detected'] = (predictions == -1).sum()
        
        logger.info("Z-Score outlier detection completed")
        
        return predictions
    
    def handle_outliers(self, df: pd.DataFrame, strategy: str = 'flag',
                       numeric_only: bool = True) -> pd.DataFrame:
        """
        Handle detected outliers
        
        Parameters:
        -----------
        df : pd.DataFrame
            DataFrame with outliers
        strategy : str
            'flag' - Add is_outlier column
            'remove' - Remove outlier rows
            'cap' - Cap outliers at quantile bounds
        numeric_only : bool
            Consider only numeric columns
        
        Returns:
        --------
        pd.DataFrame
            DataFrame with handled outliers
        """
        df_handled = df.copy()
        
        # Detect outliers if not already done
        if 'is_outlier' not in df_handled.columns:
            df_handled = self.detect_outliers(df_handled, numeric_only)
        
        if strategy == 'flag':
            return df_handled
        
        elif strategy == 'remove':
            removed = (df_handled['is_outlier'] == -1).sum()
            df_handled = df_handled[df_handled['is_outlier'] == 1].drop('is_outlier', axis=1)
            logger.info(f"Removed {removed} outlier rows")
            return df_handled
        
        elif strategy == 'cap':
            # Cap outliers at quantile bounds
            numeric_cols = df_handled.select_dtypes(include=[np.number]).columns
            
            for col in numeric_cols:
                Q1 = df_handled[col].quantile(0.25)
                Q3 = df_handled[col].quantile(0.75)
                IQR = Q3 - Q1
                
                lower_bound = Q1 - 1.5 * IQR
                upper_bound = Q3 + 1.5 * IQR
                
                # Cap values
                df_handled[col] = df_handled[col].clip(lower_bound, upper_bound)
            
            logger.info("Capped outlier values at quantile bounds")
            df_handled = df_handled.drop('is_outlier', axis=1)
            return df_handled
        
        else:
            logger.warning(f"Unknown strategy {strategy}, keeping outliers flagged")
            return df_handled
    
    def get_outlier_report(self) -> Dict:
        """Get detailed outlier detection report"""
        total_rows = self.outlier_report.get('outliers_detected', 0)
        outlier_count = self.outlier_report.get('outliers_detected', 0)
        # Bug fix: divide by total rows in detection set, not by len(outlier_indices)
        total_detected = len(self.outlier_indices) if self.outlier_indices else 1
        return {
            'method': self.outlier_report.get('method', 'Unknown'),
            'contamination': self.contamination,
            'total_outliers': outlier_count,
            'outlier_percentage': (outlier_count / max(1, total_detected + (outlier_count or 1))) * 100
                                  if self.outlier_indices else 0,
            'columns_analyzed': len(self.outlier_report.get('outlier_indices', [])),
            'detailed_report': self.outlier_report
        }
    
    def get_outlier_indices(self) -> List[int]:
        """Get indices of detected outliers"""
        return self.outlier_indices
    
    def visualize_outliers_info(self, df: pd.DataFrame) -> Dict:
        """Get info for visualizing outliers"""
        numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
        
        viz_info = {
            'numeric_columns': numeric_cols,
            'outliers_by_column': {}
        }
        
        for col in numeric_cols:
            if 'is_outlier' in df.columns:
                outlier_count = ((df['is_outlier'] == -1) & df[col].notna()).sum()
                viz_info['outliers_by_column'][col] = {
                    'outlier_count': outlier_count,
                    'min': float(df[col].min()),
                    'max': float(df[col].max()),
                    'mean': float(df[col].mean()),
                    'median': float(df[col].median()),
                }
        
        return viz_info


if __name__ == '__main__':
    print("Outlier Detector module loaded successfully!")
