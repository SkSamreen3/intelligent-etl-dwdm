"""
Data Cleaner Module
Performs comprehensive data cleaning operations
"""

import pandas as pd
import numpy as np
import logging
import re
from typing import List, Dict, Optional


logger = logging.getLogger('ETL_System')


class DataCleaner:
    """Comprehensive data cleaning"""
    
    def __init__(self):
        """Initialize data cleaner"""
        self.cleaning_log = {}
    
    def clean_dataframe(self, df: pd.DataFrame, operations: Optional[List[str]] = None) -> pd.DataFrame:
        """
        Perform comprehensive data cleaning
        
        Parameters:
        -----------
        df : pd.DataFrame
            Input data
        operations : List[str]
            List of cleaning operations to perform:
            - 'duplicates' : Remove duplicates
            - 'whitespace' : Normalize whitespace
            - 'case' : Standardize case
            - 'missing' : Mark missing patterns
            - 'special_chars' : Remove special characters
            - 'consistency' : Check consistency
        
        Returns:
        --------
        pd.DataFrame
            Cleaned data
        """
        if operations is None:
            operations = ['duplicates', 'whitespace', 'case', 'missing', 'consistency']
        
        df_cleaned = df.copy()
        self.cleaning_log = {}
        
        logger.info(f"Starting data cleaning with operations: {operations}")
        
        for operation in operations:
            if operation == 'duplicates':
                df_cleaned = self.remove_duplicates(df_cleaned)
            elif operation == 'whitespace':
                df_cleaned = self.normalize_whitespace(df_cleaned)
            elif operation == 'case':
                df_cleaned = self.standardize_case(df_cleaned)
            elif operation == 'missing':
                df_cleaned = self.mark_missing_patterns(df_cleaned)
            elif operation == 'special_chars':
                df_cleaned = self.remove_special_characters(df_cleaned)
            elif operation == 'consistency':
                df_cleaned = self.check_consistency(df_cleaned)
        
        logger.info("Data cleaning completed")
        return df_cleaned
    
    def remove_duplicates(self, df: pd.DataFrame, subset: Optional[List[str]] = None) -> pd.DataFrame:
        """Remove exact duplicate rows"""
        original_len = len(df)
        df_clean = df.drop_duplicates(subset=subset, keep='first')
        removed = original_len - len(df_clean)
        
        self.cleaning_log['duplicates_removed'] = removed
        logger.info(f"Removed {removed} duplicate rows")
        
        return df_clean
    
    def normalize_whitespace(self, df: pd.DataFrame) -> pd.DataFrame:
        """Normalize whitespace in all text columns.
        
        BUG FIX: astype(str) was converting NaN → literal 'nan'.
        We now only strip/collapse on non-null cells.
        """
        df_normalized = df.copy()
        text_cols = df_normalized.select_dtypes(include=['object']).columns
        
        changes = 0
        for col in text_cols:
            mask = df_normalized[col].notna()          # only touch non-null cells
            if not mask.any():
                continue
            before_len = df_normalized.loc[mask, col].str.len().sum()
            
            # Strip leading/trailing whitespace, then collapse multiple spaces
            df_normalized.loc[mask, col] = (
                df_normalized.loc[mask, col]
                .str.strip()
                .str.replace(r'\s+', ' ', regex=True)
            )
            after_len = df_normalized.loc[mask, col].str.len().sum()
            changes += abs(before_len - after_len)
        
        self.cleaning_log['whitespace_normalized'] = changes
        logger.info(f"Normalized whitespace in {len(text_cols)} text columns")
        return df_normalized
    
    def standardize_case(self, df: pd.DataFrame, case_style: str = 'title') -> pd.DataFrame:
        """Standardize case in categorical columns.
        
        SEMANTIC FIX: Using Title Case instead of lowercase.
          lowercase: 'Electronic City' → 'electronic city'  ❌ destroys readability
          title case: 'electronic city' → 'Electronic City'  ✔ preserves meaning
        
        NaN SAFETY: Apply only to non-null cells so real NaNs are not
        converted to the string 'nan' / 'Nan'.
        """
        df_standardized = df.copy()
        object_cols = df_standardized.select_dtypes(include=['object']).columns
        
        for col in object_cols:
            mask = df_standardized[col].notna()    # skip NaN cells
            if case_style == 'title':
                df_standardized.loc[mask, col] = df_standardized.loc[mask, col].str.title()
            elif case_style == 'lower':
                df_standardized.loc[mask, col] = df_standardized.loc[mask, col].str.lower()
            elif case_style == 'upper':
                df_standardized.loc[mask, col] = df_standardized.loc[mask, col].str.upper()
        
        self.cleaning_log['case_standardized'] = len(object_cols)
        logger.info(f"Standardized to {case_style} case in {len(object_cols)} columns")
        return df_standardized
    
    def mark_missing_patterns(self, df: pd.DataFrame) -> pd.DataFrame:
        """Identify and mark common missing value patterns"""
        df_marked = df.copy()
        
        # Common missing patterns
        missing_patterns = ['', 'NULL', 'null', 'N/A', 'n/a', 'NA', 'nan', 'NaN', 
                          'None', 'NONE', 'unknown', 'Unknown', '-', '--']
        
        changes = 0
        for col in df_marked.columns:
            if df_marked[col].dtype == 'object':
                for pattern in missing_patterns:
                    mask = df_marked[col] == pattern
                    changes += mask.sum()
                    df_marked.loc[mask, col] = np.nan
        
        self.cleaning_log['missing_patterns_marked'] = changes
        logger.info(f"Marked {changes} missing value patterns as NaN")
        
        return df_marked
    
    def remove_special_characters(self, df: pd.DataFrame, keep_pattern: str = None) -> pd.DataFrame:
        """Remove special characters from text columns"""
        df_cleaned = df.copy()
        text_cols = df_cleaned.select_dtypes(include=['object']).columns
        
        if keep_pattern is None:
            # Default: keep alphanumeric, spaces, and basic punctuation
            keep_pattern = r'[^a-zA-Z0-9\s\.\,\-\@]'
        
        changes = 0
        for col in text_cols:
            before = df_cleaned[col].astype(str).str.len().sum()
            df_cleaned[col] = df_cleaned[col].astype(str).str.replace(keep_pattern, '', regex=True)
            after = df_cleaned[col].astype(str).str.len().sum()
            changes += abs(before - after)
        
        self.cleaning_log['special_chars_removed'] = changes
        logger.info(f"Removed special characters from {len(text_cols)} columns")
        
        return df_cleaned
    
    def format_phone_numbers(self, df: pd.DataFrame, column: str) -> pd.DataFrame:
        """Standardize phone number format"""
        df_formatted = df.copy()
        
        if column not in df_formatted.columns:
            logger.warning(f"Column {column} not found")
            return df_formatted
        
        # Remove non-digits
        df_formatted[column] = df_formatted[column].astype(str).str.replace(r'\D', '', regex=True)
        
        # Format as (XXX) XXX-XXXX if 10 digits
        df_formatted[column] = df_formatted[column].apply(
            lambda x: f"({x[0:3]}) {x[3:6]}-{x[6:10]}" if len(x) == 10 else x
        )
        
        logger.info(f"Formatted phone numbers in {column}")
        
        return df_formatted
    
    def format_emails(self, df: pd.DataFrame, column: str, validate: bool = True) -> pd.DataFrame:
        """Standardize email format"""
        df_formatted = df.copy()
        
        if column not in df_formatted.columns:
            logger.warning(f"Column {column} not found")
            return df_formatted
        
        # Lowercase and strip
        df_formatted[column] = df_formatted[column].astype(str).str.lower().str.strip()
        
        # Simple email validation
        if validate:
            email_pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
            valid_emails = df_formatted[column].str.match(email_pattern, na=False)
            invalid_count = (~valid_emails).sum()
            df_formatted.loc[~valid_emails, column] = np.nan
            logger.info(f"Marked {invalid_count} invalid emails as NaN in {column}")
        
        logger.info(f"Formatted emails in {column}")
        
        return df_formatted
    
    def format_dates(self, df: pd.DataFrame, column: str, format: str = '%Y-%m-%d') -> pd.DataFrame:
        """Standardize date format"""
        df_formatted = df.copy()
        
        if column not in df_formatted.columns:
            logger.warning(f"Column {column} not found")
            return df_formatted
        
        try:
            df_formatted[column] = pd.to_datetime(df_formatted[column], errors='coerce').dt.strftime(format)
            logger.info(f"Formatted dates in {column} to {format}")
        except Exception as e:
            logger.warning(f"Failed to format dates in {column}: {e}")
        
        return df_formatted
    
    def replace_values(self, df: pd.DataFrame, replacements: Dict[str, Dict]) -> pd.DataFrame:
        """
        Replace values according to column-specific rules
        
        Parameters:
        -----------
        replacements : Dict[str, Dict]
            {column_name: {old_value: new_value}, ...}
        """
        df_replaced = df.copy()
        
        for col, repl_dict in replacements.items():
            if col in df_replaced.columns:
                df_replaced[col] = df_replaced[col].replace(repl_dict)
                logger.info(f"Replaced values in {col}: {repl_dict}")
        
        return df_replaced
    
    def check_consistency(self, df: pd.DataFrame) -> pd.DataFrame:
        """Check for basic consistency issues"""
        issues = []
        
        # Check for negative values in non-negative columns
        numeric_cols = df.select_dtypes(include=[np.number]).columns
        for col in numeric_cols:
            if col.lower() in ['price', 'quantity', 'age', 'count']:
                negatives = (df[col] < 0).sum()
                if negatives > 0:
                    issues.append(f"Column {col} has {negatives} negative values")
        
        if issues:
            logger.warning("Consistency issues found: " + "; ".join(issues))
            self.cleaning_log['consistency_issues'] = issues
        
        return df
    
    def get_cleaning_report(self) -> Dict:
        """Get report of cleaning operations performed"""
        return {
            'operations_performed': self.cleaning_log,
            'timestamp': pd.Timestamp.now().isoformat()
        }


if __name__ == '__main__':
    print("Data Cleaner module loaded successfully!")
