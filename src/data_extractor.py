"""
Data Extraction Module
Handles extraction of data from multiple sources
"""

import pandas as pd
import logging
from pathlib import Path
from typing import Union, Optional, List, Dict
from abc import ABC, abstractmethod
import sqlite3
import json


logger = logging.getLogger('ETL_System')


class DataSource(ABC):
    """Abstract base class for data sources"""
    
    @abstractmethod
    def extract(self) -> pd.DataFrame:
        """Extract data from source"""
        pass


class CSVSource(DataSource):
    """CSV file data source"""
    
    def __init__(self, filepath: str, **kwargs):
        """
        Initialize CSV source
        
        Parameters:
        -----------
        filepath : str
            Path to CSV file
        **kwargs : additional pandas read_csv arguments
        """
        self.filepath = Path(filepath)
        self.kwargs = kwargs
        
        if not self.filepath.exists():
            raise FileNotFoundError(f"CSV file not found: {filepath}")
    
    def extract(self) -> pd.DataFrame:
        """Extract data from CSV file"""
        try:
            df = pd.read_csv(self.filepath, **self.kwargs)
            logger.info(f"Successfully extracted {len(df)} rows from {self.filepath}")
            return df
        except Exception as e:
            logger.error(f"Error extracting from CSV {self.filepath}: {e}")
            raise


class ExcelSource(DataSource):
    """Excel file data source"""
    
    def __init__(self, filepath: str, sheet_name: Union[str, int] = 0, **kwargs):
        """
        Initialize Excel source
        
        Parameters:
        -----------
        filepath : str
            Path to Excel file
        sheet_name : str or int
            Sheet to read
        **kwargs : additional pandas read_excel arguments
        """
        self.filepath = Path(filepath)
        self.sheet_name = sheet_name
        self.kwargs = kwargs
        
        if not self.filepath.exists():
            raise FileNotFoundError(f"Excel file not found: {filepath}")
    
    def extract(self) -> pd.DataFrame:
        """Extract data from Excel file"""
        try:
            df = pd.read_excel(self.filepath, sheet_name=self.sheet_name, **self.kwargs)
            logger.info(f"Successfully extracted {len(df)} rows from {self.filepath}")
            return df
        except Exception as e:
            logger.error(f"Error extracting from Excel {self.filepath}: {e}")
            raise


class JSONSource(DataSource):
    """JSON file data source"""
    
    def __init__(self, filepath: str, **kwargs):
        """
        Initialize JSON source
        
        Parameters:
        -----------
        filepath : str
            Path to JSON file
        **kwargs : additional pandas read_json arguments
        """
        self.filepath = Path(filepath)
        self.kwargs = kwargs
        
        if not self.filepath.exists():
            raise FileNotFoundError(f"JSON file not found: {filepath}")
    
    def extract(self) -> pd.DataFrame:
        """Extract data from JSON file"""
        try:
            df = pd.read_json(self.filepath, **self.kwargs)
            logger.info(f"Successfully extracted {len(df)} rows from {self.filepath}")
            return df
        except Exception as e:
            logger.error(f"Error extracting from JSON {self.filepath}: {e}")
            raise


class SQLiteSource(DataSource):
    """SQLite database data source"""
    
    def __init__(self, db_path: str, query: str):
        """
        Initialize SQLite source
        
        Parameters:
        -----------
        db_path : str
            Path to SQLite database
        query : str
            SQL query to execute
        """
        self.db_path = Path(db_path)
        self.query = query
        
        if not self.db_path.exists():
            raise FileNotFoundError(f"Database not found: {db_path}")
    
    def extract(self) -> pd.DataFrame:
        """Extract data from SQLite database"""
        try:
            conn = sqlite3.connect(str(self.db_path))
            df = pd.read_sql_query(self.query, conn)
            conn.close()
            logger.info(f"Successfully extracted {len(df)} rows from database")
            return df
        except Exception as e:
            logger.error(f"Error extracting from SQLite {self.db_path}: {e}")
            raise


class DataExtractor:
    """Main data extraction coordinator"""
    
    def __init__(self):
        """Initialize data extractor"""
        self.sources: Dict[str, DataSource] = {}
        self.extracted_data: Dict[str, pd.DataFrame] = {}
    
    def add_source(self, name: str, source: DataSource) -> None:
        """Add data source"""
        self.sources[name] = source
        logger.info(f"Added data source: {name}")
    
    def extract_from_csv(self, name: str, filepath: str, **kwargs) -> None:
        """Add and extract from CSV file"""
        source = CSVSource(filepath, **kwargs)
        self.add_source(name, source)
        self.extract_source(name)
    
    def extract_from_excel(self, name: str, filepath: str, sheet_name: Union[str, int] = 0, 
                          **kwargs) -> None:
        """Add and extract from Excel file"""
        source = ExcelSource(filepath, sheet_name=sheet_name, **kwargs)
        self.add_source(name, source)
        self.extract_source(name)
    
    def extract_from_json(self, name: str, filepath: str, **kwargs) -> None:
        """Add and extract from JSON file"""
        source = JSONSource(filepath, **kwargs)
        self.add_source(name, source)
        self.extract_source(name)
    
    def extract_from_sqlite(self, name: str, db_path: str, query: str) -> None:
        """Add and extract from SQLite database"""
        source = SQLiteSource(db_path, query)
        self.add_source(name, source)
        self.extract_source(name)
    
    def extract_source(self, name: str) -> pd.DataFrame:
        """Extract data from a specific source"""
        if name not in self.sources:
            raise ValueError(f"Source '{name}' not found")
        
        try:
            data = self.sources[name].extract()
            self.extracted_data[name] = data
            return data
        except Exception as e:
            logger.error(f"Failed to extract from source '{name}': {e}")
            raise
    
    def extract_all(self) -> Dict[str, pd.DataFrame]:
        """Extract from all configured sources"""
        for name in self.sources:
            try:
                self.extract_source(name)
            except Exception as e:
                logger.warning(f"Failed to extract from '{name}': {e}")
        
        return self.extracted_data
    
    def get_extracted_data(self, name: str) -> Optional[pd.DataFrame]:
        """Get extracted data by name"""
        return self.extracted_data.get(name, None)
    
    def merge_data(self, left: str, right: str, on: Optional[List[str]] = None, 
                  how: str = 'inner', suffix: tuple = ('_x', '_y')) -> pd.DataFrame:
        """
        Merge two extracted datasets
        
        Parameters:
        -----------
        left : str
            Name of left dataset
        right : str
            Name of right dataset
        on : List[str]
            Keys to join on
        how : str
            Type of join ('inner', 'left', 'right', 'outer')
        suffix : tuple
            Suffixes for overlapping column names
        
        Returns:
        --------
        pd.DataFrame
            Merged dataset
        """
        left_df = self.get_extracted_data(left)
        right_df = self.get_extracted_data(right)
        
        if left_df is None or right_df is None:
            raise ValueError("One or both datasets not found")
        
        merged = pd.merge(left_df, right_df, on=on, how=how, suffixes=suffix)
        logger.info(f"Merged {left} and {right}: {len(merged)} rows")
        
        return merged
    
    def get_extraction_summary(self) -> Dict:
        """Get summary of extracted data"""
        summary = {
            'sources_count': len(self.sources),
            'extracted_count': len(self.extracted_data),
            'data_summary': {}
        }
        
        for name, df in self.extracted_data.items():
            summary['data_summary'][name] = {
                'rows': len(df),
                'columns': len(df.columns),
                'column_names': df.columns.tolist(),
                'memory_mb': df.memory_usage(deep=True).sum() / 1024 / 1024,
            }
        
        return summary


if __name__ == '__main__':
    # Example usage
    extractor = DataExtractor()
    
    # Extract from CSV
    # extractor.extract_from_csv('customers', 'data/raw/customers.csv')
    # df = extractor.get_extracted_data('customers')
    # print(df.head())
    
    print("Data Extractor module loaded successfully!")
