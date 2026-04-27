"""
Utility Functions Module
Common utility functions for the ETL system
"""

import pandas as pd
import numpy as np
import logging
from typing import List, Tuple, Optional, Union
from pathlib import Path
import json


def setup_logging(log_file: str = 'logs/etl.log', level: str = 'INFO') -> logging.Logger:
    """Setup logging configuration"""
    Path(log_file).parent.mkdir(parents=True, exist_ok=True)
    
    logger = logging.getLogger('ETL_System')
    logger.setLevel(getattr(logging, level))
    
    # File handler
    fh = logging.FileHandler(log_file)
    fh.setLevel(getattr(logging, level))
    
    # Console handler
    ch = logging.StreamHandler()
    ch.setLevel(getattr(logging, level))
    
    # Formatter
    formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    fh.setFormatter(formatter)
    ch.setFormatter(formatter)
    
    logger.addHandler(fh)
    logger.addHandler(ch)
    
    return logger


def read_data(filepath: str, **kwargs) -> pd.DataFrame:
    """
    Read data from various file formats
    
    Parameters:
    -----------
    filepath : str
        Path to data file
    **kwargs : additional arguments for read functions
    
    Returns:
    --------
    pd.DataFrame
        Loaded data
    """
    filepath = Path(filepath)
    extension = filepath.suffix.lower()
    
    try:
        if extension == '.csv':
            return pd.read_csv(filepath, **kwargs)
        elif extension in ['.xlsx', '.xls']:
            return pd.read_excel(filepath, **kwargs)
        elif extension == '.json':
            return pd.read_json(filepath, **kwargs)
        elif extension == '.sql':
            # SQL file - would need database connection
            raise NotImplementedError("SQL file reading requires database connection")
        else:
            raise ValueError(f"Unsupported file format: {extension}")
    except Exception as e:
        logger = logging.getLogger('ETL_System')
        logger.error(f"Error reading file {filepath}: {e}")
        raise


def save_data(df: pd.DataFrame, filepath: str, format: str = 'csv', **kwargs) -> None:
    """
    Save DataFrame to various file formats
    
    Parameters:
    -----------
    df : pd.DataFrame
        DataFrame to save
    filepath : str
        Output file path
    format : str
        Output format (csv, excel, json)
    **kwargs : additional arguments for save functions
    """
    filepath = Path(filepath)
    filepath.parent.mkdir(parents=True, exist_ok=True)
    
    try:
        if format.lower() == 'csv':
            df.to_csv(filepath, index=False, **kwargs)
        elif format.lower() in ['excel', 'xlsx']:
            df.to_excel(filepath, index=False, **kwargs)
        elif format.lower() == 'json':
            df.to_json(filepath, orient='records', **kwargs)
        else:
            raise ValueError(f"Unsupported format: {format}")
    except Exception as e:
        logger = logging.getLogger('ETL_System')
        logger.error(f"Error saving to {filepath}: {e}")
        raise


def get_data_types(df: pd.DataFrame) -> dict:
    """Get comprehensive data type information"""
    return {
        'columns': df.columns.tolist(),
        'dtypes': df.dtypes.to_dict(),
        'shape': df.shape,
        'memory_usage': df.memory_usage(deep=True).sum() / 1024 / 1024  # MB
    }


def calculate_missing_stats(df: pd.DataFrame) -> pd.DataFrame:
    """Calculate missing value statistics"""
    missing_stats = pd.DataFrame({
        'column': df.columns,
        'missing_count': [df[col].isna().sum() for col in df.columns],
        'missing_percent': [df[col].isna().sum() / len(df) * 100 for col in df.columns],
        'data_type': [df[col].dtype for col in df.columns],
    })
    return missing_stats.sort_values('missing_percent', ascending=False)


def calculate_outlier_stats(df: pd.DataFrame, numeric_only: bool = True) -> dict:
    """Calculate outlier statistics for numeric columns"""
    if numeric_only:
        df_numeric = df.select_dtypes(include=[np.number])
    else:
        df_numeric = df
    
    outlier_stats = {}
    
    for col in df_numeric.columns:
        Q1 = df_numeric[col].quantile(0.25)
        Q3 = df_numeric[col].quantile(0.75)
        IQR = Q3 - Q1
        
        lower_bound = Q1 - 1.5 * IQR
        upper_bound = Q3 + 1.5 * IQR
        
        outliers = df_numeric[(df_numeric[col] < lower_bound) | (df_numeric[col] > upper_bound)]
        
        outlier_stats[col] = {
            'Q1': float(Q1),
            'Q3': float(Q3),
            'IQR': float(IQR),
            'lower_bound': float(lower_bound),
            'upper_bound': float(upper_bound),
            'outlier_count': len(outliers),
            'outlier_percent': (len(outliers) / len(df) * 100)
        }
    
    return outlier_stats


def remove_duplicates(df: pd.DataFrame, subset: Optional[List[str]] = None, 
                     keep: str = 'first') -> Tuple[pd.DataFrame, int]:
    """
    Remove duplicate rows
    
    Returns:
    --------
    Tuple[pd.DataFrame, int]
        Cleaned DataFrame and count of removed duplicates
    """
    duplicates_count = df.duplicated(subset=subset, keep=False).sum()
    df_clean = df.drop_duplicates(subset=subset, keep=keep)
    
    return df_clean, duplicates_count - len(df_clean) + duplicates_count


def normalize_text_columns(df: pd.DataFrame, columns: Optional[List[str]] = None) -> pd.DataFrame:
    """Normalize text columns (lowercase, strip whitespace)"""
    if columns is None:
        columns = df.select_dtypes(include='object').columns
    
    df_normalized = df.copy()
    
    for col in columns:
        if col in df_normalized.columns:
            df_normalized[col] = (df_normalized[col]
                                 .astype(str)
                                 .str.lower()
                                 .str.strip())
    
    return df_normalized


def convert_to_numeric(series: pd.Series, errors: str = 'coerce') -> pd.Series:
    """Safely convert series to numeric"""
    return pd.to_numeric(series, errors=errors)


def convert_to_datetime(series: pd.Series, errors: str = 'coerce') -> pd.Series:
    """Safely convert series to datetime"""
    return pd.to_datetime(series, errors=errors)


def calculate_correlation(df: pd.DataFrame, numeric_only: bool = True) -> pd.DataFrame:
    """Calculate correlation matrix"""
    if numeric_only:
        df_numeric = df.select_dtypes(include=[np.number])
    else:
        df_numeric = df
    
    return df_numeric.corr()


def get_data_summary(df: pd.DataFrame) -> dict:
    """Generate comprehensive data summary"""
    summary = {
        'shape': {
            'rows': len(df),
            'columns': len(df.columns)
        },
        'memory_usage_mb': df.memory_usage(deep=True).sum() / 1024 / 1024,
        'columns_info': [],
        'missing_values': calculate_missing_stats(df).to_dict('records'),
        'duplicates': df.duplicated().sum(),
        'numeric_summary': df.describe().to_dict(),
    }
    
    for col in df.columns:
        summary['columns_info'].append({
            'column': col,
            'dtype': str(df[col].dtype),
            'unique_values': df[col].nunique(),
            'null_count': df[col].isna().sum(),
        })
    
    return summary


def export_report(report: dict, filepath: str) -> None:
    """Export report as JSON"""
    filepath = Path(filepath)
    filepath.parent.mkdir(parents=True, exist_ok=True)
    
    with open(filepath, 'w') as f:
        json.dump(report, f, indent=2, default=str)


def batch_process(df: pd.DataFrame, batch_size: int, func):
    """
    Process DataFrame in batches
    
    Parameters:
    -----------
    df : pd.DataFrame
        Input data
    batch_size : int
        Size of each batch
    func : callable
        Function to apply to each batch
    
    Returns:
    --------
    list
        Results from processing each batch
    """
    results = []
    for i in range(0, len(df), batch_size):
        batch = df.iloc[i:i + batch_size]
        results.append(func(batch))
    
    return results


if __name__ == '__main__':
    print("Utility functions module loaded successfully!")
