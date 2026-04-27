"""
Data Normalization Module
Perform data scaling and normalization
"""

import pandas as pd
import numpy as np
import logging
from typing import Dict, List, Optional, Tuple
from sklearn.preprocessing import StandardScaler, RobustScaler, MinMaxScaler, QuantileTransformer


logger = logging.getLogger('ETL_System')


class DataNormalizer:
    """Normalize and scale data"""
    
    def __init__(self, method: str = 'auto'):
        """
        Initialize data normalizer
        
        Parameters:
        -----------
        method : str
            'auto' - Automatically choose based on data distribution
            'standard' - StandardScaler (Z-score)
            'robust' - RobustScaler (resistant to outliers)
            'minmax' - MinMaxScaler (0-1 range)
            'quantile' - QuantileTransformer (uniform/normal distribution)
        """
        self.method = method
        self.scalers = {}
        self.normalization_params = {}
    
    def normalize_dataframe(self, df: pd.DataFrame, numeric_only: bool = True,
                          preserve_original: bool = False) -> Tuple[pd.DataFrame, Dict]:
        """
        Normalize numeric columns in DataFrame
        
        Parameters:
        -----------
        df : pd.DataFrame
            Input data
        numeric_only : bool
            Only normalize numeric columns
        preserve_original : bool
            Keep original values in separate columns
        
        Returns:
        --------
        Tuple[pd.DataFrame, Dict]
            Normalized DataFrame and normalization parameters
        """
        df_normalized = df.copy()
        
        # Get numeric columns
        if numeric_only:
            numeric_cols = df_normalized.select_dtypes(include=[np.number]).columns.tolist()
        else:
            numeric_cols = df_normalized.columns.tolist()
        
        if not numeric_cols:
            logger.warning("No numeric columns found for normalization")
            return df_normalized, {}
        
        logger.info(f"Normalizing {len(numeric_cols)} numeric columns")
        
        # Apply normalization
        for col in numeric_cols:
            if df_normalized[col].notna().sum() == 0:
                logger.warning(f"Column {col} is all NaN, skipping")
                continue
            
            # Preserve original if requested
            if preserve_original:
                df_normalized[f'{col}_original'] = df_normalized[col].copy()
            
            # Choose and apply scaler
            scaler = self._choose_scaler(df_normalized[col], col)
            normalized_values = self._apply_scaler(df_normalized[col], scaler, col)
            df_normalized[col] = normalized_values
        
        return df_normalized, self.normalization_params
    
    def _choose_scaler(self, series: pd.Series, col_name: str):
        """Choose appropriate scaler based on data characteristics"""
        if self.method != 'auto':
            return self._get_scaler(self.method)
        
        # Analyze data distribution
        clean_series = series.dropna()
        
        if len(clean_series) == 0:
            return StandardScaler()
        
        # Calculate statistics
        skewness = clean_series.skew()
        kurtosis = clean_series.kurtosis()
        
        Q1 = clean_series.quantile(0.25)
        Q3 = clean_series.quantile(0.75)
        IQR = Q3 - Q1
        
        lower_bound = Q1 - 1.5 * IQR
        upper_bound = Q3 + 1.5 * IQR
        outlier_ratio = ((clean_series < lower_bound) | (clean_series > upper_bound)).sum() / len(clean_series)
        
        # Choose scaler based on data characteristics
        if outlier_ratio > 0.05 or abs(skewness) > 1:
            logger.debug(f"Column {col_name}: Using RobustScaler (outliers or skewed)")
            return RobustScaler()
        elif abs(skewness) > 0.5:
            logger.debug(f"Column {col_name}: Using QuantileTransformer (skewed)")
            return QuantileTransformer(output_distribution='uniform', random_state=42)
        else:
            logger.debug(f"Column {col_name}: Using StandardScaler (normal)")
            return StandardScaler()
    
    def _get_scaler(self, method: str):
        """Get scaler object"""
        scalers = {
            'standard': StandardScaler(),
            'robust': RobustScaler(),
            'minmax': MinMaxScaler(),
            'quantile': QuantileTransformer(output_distribution='uniform', random_state=42)
        }
        
        return scalers.get(method.lower(), StandardScaler())
    
    def _apply_scaler(self, series: pd.Series, scaler, col_name: str) -> pd.Series:
        """Apply scaler to series"""
        try:
            # Handle missing values
            mask_nan = series.isna()
            values_clean = series[~mask_nan].values.reshape(-1, 1)
            
            # Fit and transform
            scaled_values = scaler.fit_transform(values_clean).flatten()
            
            # Create result series
            result = pd.Series(index=series.index, dtype=float)
            result[~mask_nan] = scaled_values
            result[mask_nan] = np.nan
            
            # Store scaler and parameters
            self.scalers[col_name] = scaler
            self.normalization_params[col_name] = {
                'scaler_type': type(scaler).__name__,
                'has_transform': hasattr(scaler, 'transform')
            }
            
            return result
        
        except Exception as e:
            logger.error(f"Error scaling column {col_name}: {e}")
            return series
    
    def normalize_column(self, series: pd.Series, column_name: str,
                        method: Optional[str] = None) -> pd.Series:
        """Normalize a single column"""
        if method is None:
            method = self.method
        
        scaler = self._choose_scaler(series, column_name) if method == 'auto' else self._get_scaler(method)
        
        return self._apply_scaler(series, scaler, column_name)
    
    def clip_outliers(self, df: pd.DataFrame, numeric_only: bool = True,
                     threshold: float = 3.0) -> Tuple[pd.DataFrame, Dict]:
        """
        Cap outliers at specified standard deviations
        
        Parameters:
        -----------
        threshold : float
            Number of standard deviations (default 3 = ~99.7% of data)
        
        Returns:
        --------
        Tuple[pd.DataFrame, Dict]
            DataFrame with clipped outliers and clipping report
        """
        df_clipped = df.copy()
        clipping_report = {}
        
        if numeric_only:
            numeric_cols = df_clipped.select_dtypes(include=[np.number]).columns.tolist()
        else:
            numeric_cols = df_clipped.columns.tolist()
        
        for col in numeric_cols:
            clean = df_clipped[col].dropna()
            
            if len(clean) == 0:
                continue
            
            # Calculate bounds
            mean = clean.mean()
            std = clean.std()
            lower_bound = mean - threshold * std
            upper_bound = mean + threshold * std
            
            # Count clipping
            clipped_count = ((df_clipped[col] < lower_bound) | (df_clipped[col] > upper_bound)).sum()
            
            if clipped_count > 0:
                df_clipped[col] = df_clipped[col].clip(lower_bound, upper_bound)
                clipping_report[col] = {
                    'clipped_count': clipped_count,
                    'lower_bound': lower_bound,
                    'upper_bound': upper_bound
                }
                logger.info(f"Clipped {clipped_count} outliers in {col}")
        
        return df_clipped, clipping_report
    
    def log_transform(self, series: pd.Series, base: float = np.e) -> pd.Series:
        """Apply log transformation to handle skewed distributions"""
        # Handle negative values and zeros
        if (series <= 0).any():
            # Shift to make all values positive
            shift = abs(series.min()) + 1
            transformed = np.log(series + shift)
        else:
            transformed = np.log(series) / np.log(base)
        
        return transformed
    
    def boxcox_transform(self, series: pd.Series) -> Tuple[pd.Series, float]:
        """Apply Box-Cox transformation (requires positive values)"""
        from scipy import stats
        
        try:
            # Ensure positive values
            if (series <= 0).any():
                shift = abs(series.min()) + 1
                series_positive = series + shift
            else:
                series_positive = series
                shift = 0
            
            # Apply Box-Cox
            transformed, lambda_param = stats.boxcox(series_positive.dropna())
            
            logger.info(f"Box-Cox transformation applied with lambda={lambda_param:.4f}")
            
            # Create result series with NaN preserved
            result = pd.Series(index=series.index, dtype=float)
            result[series.notna()] = transformed
            result[series.isna()] = np.nan
            
            return result, lambda_param
        
        except Exception as e:
            logger.warning(f"Box-Cox transformation failed: {e}")
            return series, None
    
    def inverse_transform_dataframe(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Revert scaled data back to its original scale using stored scalers.
        """
        df_inv = df.copy()
        
        for col, scaler in self.scalers.items():
            if col in df_inv.columns and hasattr(scaler, 'inverse_transform'):
                try:
                    mask_nan = df_inv[col].isna()
                    if not mask_nan.all():
                        values_clean = df_inv[col][~mask_nan].values.reshape(-1, 1)
                        inv_values = scaler.inverse_transform(values_clean).flatten()
                        # Use iloc or lock carefully
                        subset_indices = df_inv.index[~mask_nan]
                        df_inv.loc[subset_indices, col] = inv_values
                    logger.info(f"Applied inverse transformation to column {col}")
                except Exception as e:
                    logger.error(f"Error inverse transforming column {col}: {e}")
                    
        return df_inv
    
    def get_normalization_summary(self) -> Dict:
        """Get summary of normalization applied"""
        summary = {
            'method': self.method,
            'columns_normalized': len(self.scalers),
            'scalers_used': {col: type(scaler).__name__ 
                           for col, scaler in self.scalers.items()},
            'normalization_params': self.normalization_params
        }
        
        return summary


if __name__ == '__main__':
    print("Data Normalizer module loaded successfully!")
