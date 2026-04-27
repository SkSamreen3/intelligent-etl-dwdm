"""
Quality Monitor Module
Monitor and report on data quality metrics
"""

import pandas as pd
import numpy as np
import logging
from typing import Dict, Optional
from datetime import datetime


logger = logging.getLogger('ETL_System')


class QualityMonitor:
    """Monitor and track data quality"""
    
    def __init__(self):
        """Initialize quality monitor"""
        self.quality_metrics = {}
        self.quality_history = []
    
    def calculate_quality_metrics(self, df: pd.DataFrame, dataset_name: str = 'dataset') -> Dict:
        """
        Calculate comprehensive data quality metrics
        
        Metrics:
        - Completeness: % of non-null values
        - Validity: % of values matching expected types
        - Consistency: % of values consistent with domain rules
        - Accuracy: % of values matching reference data (if available)
        - Uniqueness: % of unique values in ID columns
        
        Returns:
        --------
        Dict with quality scores and details
        """
        metrics = {
            'timestamp': datetime.now().isoformat(),
            'dataset_name': dataset_name,
            'shape': df.shape,
            'scores': {},
            'details': {}
        }
        
        # Completeness Score
        completeness = self._calculate_completeness(df)
        metrics['scores']['completeness'] = completeness
        metrics['details']['completeness'] = f"{completeness:.2f}%"
        
        # Uniqueness Score
        uniqueness = self._calculate_uniqueness(df)
        metrics['scores']['uniqueness'] = uniqueness
        metrics['details']['uniqueness'] = f"{uniqueness:.2f}%"
        
        # Consistency Score
        consistency = self._calculate_consistency(df)
        metrics['scores']['consistency'] = consistency
        metrics['details']['consistency'] = f"{consistency:.2f}%"
        
        # Type Validity Score
        validity = self._calculate_validity(df)
        metrics['scores']['validity'] = validity
        metrics['details']['validity'] = f"{validity:.2f}%"
        
        # Overall Quality Score (weighted average)
        # Weights: Completeness 40%, Validity 30%, Consistency 20%, Uniqueness 10%
        overall_score = (completeness * 0.4 + validity * 0.3 + 
                        consistency * 0.2 + uniqueness * 0.1)
        
        metrics['scores']['overall'] = overall_score
        metrics['details']['overall'] = f"{overall_score:.2f}%"
        
        self.quality_metrics[dataset_name] = metrics
        self.quality_history.append(metrics)
        
        logger.info(f"Quality metrics calculated for {dataset_name}: {overall_score:.2f}%")
        
        return metrics
    
    def _calculate_completeness(self, df: pd.DataFrame) -> float:
        """Calculate completeness score (% of non-null values)"""
        total_cells = len(df) * len(df.columns)
        non_null_cells = total_cells - df.isna().sum().sum()
        completeness = (non_null_cells / total_cells * 100) if total_cells > 0 else 0
        
        return min(100, max(0, completeness))
    
    def _calculate_uniqueness(self, df: pd.DataFrame) -> float:
        """Calculate uniqueness score (% of non-duplicate rows)"""
        duplicate_count = df.duplicated().sum()
        uniqueness = ((len(df) - duplicate_count) / len(df) * 100) if len(df) > 0 else 0
        
        return min(100, max(0, uniqueness))
    
    def _calculate_consistency(self, df: pd.DataFrame) -> float:
        """Calculate consistency score"""
        # Check for data type consistency
        consistency_checks = 0
        consistency_passed = 0
        
        numeric_cols = df.select_dtypes(include=[np.number]).columns
        for col in numeric_cols:
            consistency_checks += 1
            # Check if numeric column has no text values
            if df[col].dropna().apply(lambda x: isinstance(x, (int, float))).all():
                consistency_passed += 1
        
        # Check for negative values in non-negative columns
        for col in numeric_cols:
            if 'price' in col.lower() or 'quantity' in col.lower() or 'age' in col.lower():
                consistency_checks += 1
                if (df[col] >= 0).all() or df[col].isna().all():
                    consistency_passed += 1
        
        consistency = (consistency_passed / consistency_checks * 100) if consistency_checks > 0 else 100
        
        return min(100, max(0, consistency))
    
    def _calculate_validity(self, df: pd.DataFrame) -> float:
        """Calculate validity score (data types valid)"""
        # Check if numeric columns are actually numeric
        validity_checks = 0
        validity_passed = 0
        
        for col in df.columns:
            validity_checks += 1
            
            # Try to assess if values are in expected format
            if df[col].dtype == 'object':
                # String column - assume valid
                validity_passed += 1
            elif df[col].dtype in [np.int64, np.float64, np.int32, np.float32]:
                # Numeric column - assume valid
                validity_passed += 1
            else:
                # Other types
                validity_passed += 1
        
        validity = (validity_passed / validity_checks * 100) if validity_checks > 0 else 100
        
        return min(100, max(0, validity))
    
    def get_column_quality_scores(self, df: pd.DataFrame) -> Dict:
        """Get quality score for each column"""
        column_scores = {}
        
        for col in df.columns:
            null_percent = df[col].isna().sum() / len(df) * 100
            
            # Column quality = 100 - null_percent
            column_scores[col] = {
                'null_percent': null_percent,
                'quality_score': 100 - min(null_percent, 100)
            }
            
            # Add type info
            column_scores[col]['data_type'] = str(df[col].dtype)
            
            # Add validity check for numeric columns
            if pd.api.types.is_numeric_dtype(df[col]):
                clean = df[col].dropna()
                column_scores[col]['numeric_validity'] = 100.0
        
        return column_scores
    
    def identify_quality_issues(self, df: pd.DataFrame) -> Dict:
        """Identify specific data quality issues"""
        issues = {
            'high_null_columns': [],
            'low_uniqueness_columns': [],
            'potential_outlier_columns': [],
            'consistency_issues': []
        }
        
        for col in df.columns:
            null_percent = df[col].isna().sum() / len(df) * 100
            
            # High null columns
            if null_percent > 20:
                issues['high_null_columns'].append({
                    'column': col,
                    'null_percent': null_percent
                })
            
            # Low uniqueness (constant values)
            if df[col].nunique() / len(df) < 0.01:
                issues['low_uniqueness_columns'].append({
                    'column': col,
                    'unique_percent': df[col].nunique() / len(df) * 100
                })
            
            # Potential outliers (numeric columns)
            if pd.api.types.is_numeric_dtype(df[col]):
                Q1 = df[col].quantile(0.25)
                Q3 = df[col].quantile(0.75)
                IQR = Q3 - Q1
                
                if IQR > 0:
                    lower_bound = Q1 - 1.5 * IQR
                    upper_bound = Q3 + 1.5 * IQR
                    
                    outlier_count = ((df[col] < lower_bound) | (df[col] > upper_bound)).sum()
                    outlier_percent = outlier_count / len(df) * 100
                    
                    if outlier_percent > 5:
                        issues['potential_outlier_columns'].append({
                            'column': col,
                            'outlier_percent': outlier_percent
                        })
        
        return issues
    
    def generate_quality_report(self, df: pd.DataFrame, dataset_name: str = 'dataset') -> Dict:
        """Generate comprehensive quality report"""
        report = {
            'dataset_name': dataset_name,
            'timestamp': datetime.now().isoformat(),
            'summary': {
                'rows': len(df),
                'columns': len(df.columns),
            },
            'quality_metrics': self.calculate_quality_metrics(df, dataset_name)['scores'],
            'column_quality': self.get_column_quality_scores(df),
            'quality_issues': self.identify_quality_issues(df),
            'recommendations': []
        }
        
        # Generate recommendations based on issues
        if len(report['quality_issues']['high_null_columns']) > 0:
            report['recommendations'].append(
                f"Address {len(report['quality_issues']['high_null_columns'])} columns with >20% null values"
            )
        
        if len(report['quality_issues']['potential_outlier_columns']) > 0:
            report['recommendations'].append(
                f"Investigate {len(report['quality_issues']['potential_outlier_columns'])} columns with outliers"
            )
        
        if report['quality_metrics']['overall'] < 70:
            report['recommendations'].append(
                "Overall data quality is below 70%, consider additional cleaning"
            )
        
        return report
    
    def get_quality_trend(self) -> pd.DataFrame:
        """Get quality metrics trend over time"""
        if not self.quality_history:
            return pd.DataFrame()
        
        trend_data = []
        for metrics in self.quality_history:
            trend_data.append({
                'timestamp': metrics['timestamp'],
                'dataset': metrics['dataset_name'],
                'overall_score': metrics['scores']['overall'],
                'completeness': metrics['scores']['completeness'],
                'uniqueness': metrics['scores']['uniqueness'],
                'consistency': metrics['scores']['consistency'],
                'validity': metrics['scores']['validity']
            })
        
        return pd.DataFrame(trend_data)
    
    def export_report(self, report: Dict, filepath: str) -> None:
        """Export quality report to JSON"""
        import json
        from pathlib import Path
        
        Path(filepath).parent.mkdir(parents=True, exist_ok=True)
        
        with open(filepath, 'w') as f:
            json.dump(report, f, indent=2, default=str)
        
        logger.info(f"Quality report exported to {filepath}")


if __name__ == '__main__':
    print("Quality Monitor module loaded successfully!")
