"""
Intelligent ETL Automation System
A machine learning-based ETL system for data warehousing
"""

__version__ = '1.0.0'
__author__ = 'Data Warehousing & Data Mining Team'

from src.etl_pipeline import IntelligentETLPipeline
from src.config import get_config
from src.data_extractor import DataExtractor
from src.data_profiler import DataProfiler
from src.data_cleaner import DataCleaner
from src.missing_value_handler import MissingValueHandler
from src.outlier_detector import OutlierDetector
from src.data_normalizer import DataNormalizer
from src.quality_monitor import QualityMonitor
from src.warehouse_loader import WarehouseLoader

__all__ = [
    'IntelligentETLPipeline',
    'get_config',
    'DataExtractor',
    'DataProfiler',
    'DataCleaner',
    'MissingValueHandler',
    'OutlierDetector',
    'DataNormalizer',
    'QualityMonitor',
    'WarehouseLoader'
]
