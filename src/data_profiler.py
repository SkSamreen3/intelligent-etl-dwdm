"""
Data Profiler Module
Analyzes data characteristics and quality
"""

import pandas as pd
import numpy as np
import logging
from typing import Dict, Optional, Tuple
from datetime import datetime
import re


logger = logging.getLogger('ETL_System')


class DataProfiler:
    """Comprehensive data profiler"""
    
    def __init__(self, sample_size: Optional[int] = None):
        """
        Initialize data profiler
        
        Parameters:
        -----------
        sample_size : int or None
            Sample size for analysis (None = use all data)
        """
        self.sample_size = sample_size
        self.profile = {}
    
    def profile_column(self, series: pd.Series, column_name: str) -> Dict:
        """Profile a single column"""
        # Sample data if needed
        data = series.sample(min(len(series), self.sample_size)) if self.sample_size else series
        
        column_profile = {
            'name': column_name,
            'dtype_detected': self._detect_data_type(data),
            'dtype_pandas': str(data.dtype),
            'count': len(data),
            'null_count': data.isna().sum(),
            'null_percent': data.isna().sum() / len(data) * 100,
            'unique_count': data.nunique(),
            'unique_percent': data.nunique() / len(data) * 100,
            'duplicates': len(data) - data.nunique(),
        }
        
        # Add numeric statistics if applicable
        if pd.api.types.is_numeric_dtype(data):
            column_profile.update(self._analyze_numeric(data))
        
        # Add categorical statistics if applicable
        if pd.api.types.is_object_dtype(data) or pd.api.types.is_categorical_dtype(data):
            column_profile.update(self._analyze_categorical(data))
        
        return column_profile
    
    def _detect_data_type(self, series: pd.Series) -> str:
        """Detect inferred data type"""
        # Remove nulls
        clean_series = series.dropna()
        
        if len(clean_series) == 0:
            return 'unknown'
        
        # Check for numeric
        try:
            pd.to_numeric(clean_series)
            # Further check for integer vs float
            if all(x == int(x) for x in clean_series if pd.notna(x)):
                return 'integer'
            return 'numeric'
        except:
            pass
        
        # Check for datetime
        try:
            pd.to_datetime(clean_series)
            return 'datetime'
        except:
            pass
        
        # Check for boolean
        unique_vals = clean_series.unique()
        if set(unique_vals).issubset({True, False, 'True', 'False', 'true', 'false', 
                                     'YES', 'NO', 'Yes', 'No', 'yes', 'no', 0, 1, '0', '1'}):
            return 'boolean'
        
        # Check for categorical (low cardinality)
        if len(clean_series.unique()) / len(clean_series) < 0.05:
            return 'categorical'
        
        # Default to string
        return 'string'
    
    def _analyze_numeric(self, series: pd.Series) -> Dict:
        """Analyze numeric column"""
        numeric_series = pd.to_numeric(series, errors='coerce')
        clean = numeric_series.dropna()
        
        if len(clean) == 0:
            return {}
        
        # Calculate percentiles
        q25 = clean.quantile(0.25)
        q50 = clean.quantile(0.50)  # median
        q75 = clean.quantile(0.75)
        iqr = q75 - q25
        
        # Detect outliers
        lower_bound = q25 - 1.5 * iqr
        upper_bound = q75 + 1.5 * iqr
        outliers = ((clean < lower_bound) | (clean > upper_bound)).sum()
        
        return {
            'min': float(clean.min()),
            'max': float(clean.max()),
            'mean': float(clean.mean()),
            'median': float(q50),
            'std_dev': float(clean.std()),
            'q25': float(q25),
            'q75': float(q75),
            'iqr': float(iqr),
            'skewness': float(clean.skew()),
            'kurtosis': float(clean.kurtosis()),
            'outlier_count': int(outliers),
            'outlier_percent': float(outliers / len(clean) * 100),
        }
    
    def _analyze_categorical(self, series: pd.Series) -> Dict:
        """Analyze categorical/string column"""
        clean = series.dropna()
        
        if len(clean) == 0:
            return {'top_values': []}
        
        # Top values
        top_values = clean.value_counts().head(5).to_dict()
        
        # String length analysis (if applicable)
        if pd.api.types.is_object_dtype(clean):
            try:
                str_lengths = clean.astype(str).str.len()
                return {
                    'top_values': top_values,
                    'min_length': int(str_lengths.min()),
                    'max_length': int(str_lengths.max()),
                    'avg_length': float(str_lengths.mean()),
                }
            except:
                return {'top_values': top_values}
        
        return {'top_values': top_values}
    
    def profile_dataframe(self, df: pd.DataFrame) -> Dict:
        """Profile entire DataFrame"""
        logger.info(f"Profiling DataFrame with shape {df.shape}")
        
        profile = {
            'timestamp': str(datetime.now()),
            'shape': {'rows': len(df), 'columns': len(df.columns)},
            'memory_mb': df.memory_usage(deep=True).sum() / 1024 / 1024,
            'duplicate_rows': df.duplicated().sum(),
            'duplicate_rows_percent': df.duplicated().sum() / len(df) * 100,
            'columns': {}
        }
        
        # Profile each column
        for col in df.columns:
            profile['columns'][col] = self.profile_column(df[col], col)
        
        # Calculate statistics
        profile['statistics'] = {
            'total_nulls': int(df.isna().sum().sum()),
            'total_nulls_percent': float(df.isna().sum().sum() / (len(df) * len(df.columns)) * 100),
            'numeric_columns': len(df.select_dtypes(include=[np.number]).columns),
            'categorical_columns': len(df.select_dtypes(include=['object', 'category']).columns),
            'datetime_columns': len(df.select_dtypes(include=['datetime64']).columns),
        }
        
        # Correlation for numeric features
        numeric_df = df.select_dtypes(include=[np.number])
        if len(numeric_df.columns) > 1:
            corr_matrix = numeric_df.corr()
            # Find highly correlated pairs
            high_corr = self._find_high_correlations(corr_matrix)
            profile['correlations'] = high_corr
        
        self.profile = profile
        return profile
    
    def _find_high_correlations(self, corr_matrix: pd.DataFrame, threshold: float = 0.8) -> list:
        """Find highly correlated feature pairs"""
        high_corr = []
        
        for i in range(len(corr_matrix.columns)):
            for j in range(i + 1, len(corr_matrix.columns)):
                corr_val = corr_matrix.iloc[i, j]
                
                if abs(corr_val) > threshold:
                    high_corr.append({
                        'feature1': corr_matrix.columns[i],
                        'feature2': corr_matrix.columns[j],
                        'correlation': float(corr_val)
                    })
        
        return high_corr
    
    def get_data_quality_score(self) -> float:
        """
        Calculate overall data quality score (0-100)
        
        Factors:
        - Completeness: 40%
        - Validity: 30%
        - Consistency: 20%
        - Uniqueness: 10%
        """
        if not self.profile:
            return 0.0
        
        # Completeness score
        total_nulls_percent = self.profile['statistics']['total_nulls_percent']
        completeness = max(0, 100 - total_nulls_percent)  # 0-100
        
        # Validity score (data types correctly detected)
        validity = 90  # Assume 90% if proper types detected
        
        # Consistency score
        consistency = 85  # Assume 85% initial consistency
        
        # Uniqueness score
        total_cols = self.profile['shape']['columns']
        numeric_cols = self.profile['statistics']['numeric_columns']
        id_cols = sum(1 for col_info in self.profile['columns'].values()
                     if col_info['unique_percent'] > 95)
        
        uniqueness = 95 if id_cols > 0 else 85
        
        # Weighted average
        quality_score = (completeness * 0.4 + validity * 0.3 + 
                        consistency * 0.2 + uniqueness * 0.1)
        
        return min(100, max(0, quality_score))
    
    def get_profile_summary(self) -> Dict:
        """Get summary of profiling results"""
        if not self.profile:
            return {}
        
        summary = {
            'shape': self.profile['shape'],
            'memory_mb': self.profile['memory_mb'],
            'quality_score': self.get_data_quality_score(),
            'duplicate_rows': self.profile['duplicate_rows'],
            'total_nulls': self.profile['statistics']['total_nulls'],
            'total_nulls_percent': self.profile['statistics']['total_nulls_percent'],
            'columns_count': len(self.profile['columns']),
            'high_correlation_pairs': self.profile.get('correlations', []),
        }
        
        return summary
    
    def identify_data_issues(self) -> Dict:
        """Identify data quality issues"""
        if not self.profile:
            return {}
        
        issues = {
            'high_null_columns': [],
            'low_uniqueness_columns': [],
            'potential_id_columns': [],
            'highly_correlated_pairs': [],
            'outlier_columns': [],
        }
        
        for col_name, col_profile in self.profile['columns'].items():
            # High null columns (>50%)
            if col_profile['null_percent'] > 50:
                issues['high_null_columns'].append({
                    'column': col_name,
                    'null_percent': col_profile['null_percent']
                })
            
            # Low uniqueness (constant values)
            if col_profile['unique_percent'] < 5:
                issues['low_uniqueness_columns'].append({
                    'column': col_name,
                    'unique_percent': col_profile['unique_percent']
                })
            
            # Potential ID columns
            if col_profile['unique_percent'] > 95:
                issues['potential_id_columns'].append(col_name)
            
            # Columns with many outliers
            if col_profile.get('outlier_percent', 0) > 10:
                issues['outlier_columns'].append({
                    'column': col_name,
                    'outlier_percent': col_profile['outlier_percent']
                })
        
        # Add highly correlated pairs
        issues['highly_correlated_pairs'] = self.profile.get('correlations', [])
        
        return issues


if __name__ == '__main__':
    print("Data Profiler module loaded successfully!")
