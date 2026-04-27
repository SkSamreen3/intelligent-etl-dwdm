"""
Main ETL Pipeline Module
Orchestrates the entire intelligent ETL process
"""

import pandas as pd
import logging
import json
from pathlib import Path
from typing import Dict, Optional, List
from datetime import datetime

from src.config import get_config
from src.data_extractor import DataExtractor
from src.data_profiler import DataProfiler
from src.data_cleaner import DataCleaner
from src.missing_value_handler import MissingValueHandler
from src.outlier_detector import OutlierDetector
from src.data_normalizer import DataNormalizer
from src.quality_monitor import QualityMonitor
from src.warehouse_loader import WarehouseLoader
from src.utils import setup_logging, save_data
from src.discrete_data_handler import DiscreteDataHandler


class IntelligentETLPipeline:
    """Main intelligent ETL pipeline orchestrator"""
    
    def __init__(self, config_path: str = 'config/config.yaml'):
        """
        Initialize ETL pipeline
        
        Parameters:
        -----------
        config_path : str
            Path to configuration file
        """
        self.config = get_config(config_path)
        self.logger = setup_logging(
            self.config.get('logging.file', 'logs/etl.log'),
            self.config.get('logging.level', 'INFO')
        )
        
        # Initialize components
        self.extractor = DataExtractor()
        self.profiler = DataProfiler(
            sample_size=self.config.get('profiling.sample_size', 1000)
        )
        self.cleaner = DataCleaner()
        
        # Load discrete columns configuration for count data post-processing
        discrete_columns_config = self.config.get('discrete_data.columns', {})
        
        self.missing_handler = MissingValueHandler(
            method=self.config.get('missing_values.method', 'knn'),
            knn_neighbors=self.config.get('missing_values.knn_neighbors', 5),
            discrete_columns=discrete_columns_config
        )
        self.outlier_detector = OutlierDetector(
            method=self.config.get('outlier_detection.method', 'isolation_forest'),
            contamination=self.config.get('outlier_detection.contamination', 0.05)
        )
        self.normalizer = DataNormalizer(
            method=self.config.get('normalization.method', 'auto')
        )
        self.quality_monitor = QualityMonitor()
        
        self.warehouse = None
        self.pipeline_log = {}
        
        self.logger.info("Intelligent ETL Pipeline initialized successfully")
    
    def run(self, input_data: pd.DataFrame = None, input_path: str = None,
            output_path: str = None, warehouse_table: str = 'processed_data',
            save_intermediate: bool = False) -> Dict:
        """
        Run complete ETL pipeline
        
        Parameters:
        -----------
        input_data : pd.DataFrame
            Input DataFrame (alternative to input_path)
        input_path : str
            Path to input data file
        output_path : str
            Path to save processed data
        warehouse_table : str
            Name of warehouse table
        save_intermediate : bool
            Save intermediate results
        
        Returns:
        --------
        Dict with pipeline results and metrics
        """
        step_start = datetime.now()
        pipeline_result = {
            'status': 'initializing',
            'steps': {},
            'metrics': {},
            'timestamp': step_start.isoformat()
        }
        
        try:
            step_timers = {}   # tracks start time of each step
            
            # Step 1: Extract
            self.logger.info("=" * 60)
            self.logger.info("STEP 1: DATA EXTRACTION")
            self.logger.info("=" * 60)
            step_timers['extraction'] = datetime.now()
            
            df_raw = self._extract_data(input_data, input_path)
            pipeline_result['steps']['extraction'] = {
                'rows': len(df_raw),
                'columns': len(df_raw.columns),
                'memory_mb': round(df_raw.memory_usage(deep=True).sum() / 1024 / 1024, 3),
                'duration_s': round((datetime.now() - step_timers['extraction']).total_seconds(), 3)
            }
            
            if save_intermediate:
                save_data(df_raw, f"{output_path}/01_raw.csv" if output_path else "data/processed/01_raw.csv")
            
            # Step 2: Profile
            self.logger.info("=" * 60)
            self.logger.info("STEP 2: DATA PROFILING")
            self.logger.info("=" * 60)
            step_timers['profiling'] = datetime.now()
            
            profile = self.profiler.profile_dataframe(df_raw)
            pipeline_result['steps']['profiling'] = self.profiler.get_profile_summary()
            pipeline_result['steps']['profiling']['duration_s'] = round(
                (datetime.now() - step_timers['profiling']).total_seconds(), 3)
            pipeline_result['steps']['data_issues'] = self.profiler.identify_data_issues()
            
            # Step 3: Clean
            self.logger.info("=" * 60)
            self.logger.info("STEP 3: DATA CLEANING")
            self.logger.info("=" * 60)
            step_timers['cleaning'] = datetime.now()
            
            df_cleaned = self.cleaner.clean_dataframe(df_raw)
            cleaning_report = self.cleaner.get_cleaning_report()
            cleaning_report['duration_s'] = round(
                (datetime.now() - step_timers['cleaning']).total_seconds(), 3)
            pipeline_result['steps']['cleaning'] = cleaning_report
            
            if save_intermediate:
                save_data(df_cleaned, f"{output_path}/02_cleaned.csv" if output_path else "data/processed/02_cleaned.csv")
            
            # Step 4: Handle Missing Values
            self.logger.info("=" * 60)
            self.logger.info("STEP 4: MISSING VALUE IMPUTATION")
            self.logger.info("=" * 60)
            
            step_timers['imputation'] = datetime.now()
            df_imputed = self.missing_handler.handle_missing_values(
                df_cleaned,
                strategy=self.config.get('missing_values.method', 'auto')
            )
            imp_report = self.missing_handler.get_missing_value_report()
            imp_report['duration_s'] = round(
                (datetime.now() - step_timers['imputation']).total_seconds(), 3)
            pipeline_result['steps']['imputation'] = imp_report
            
            # --- CRITICAL: Reset index once here, keep stable for the rest of the pipeline ---
            df_imputed = df_imputed.reset_index(drop=True)
            
            if save_intermediate:
                save_data(df_imputed, f"{output_path}/03_imputed.csv" if output_path else "data/processed/03_imputed.csv")
            
            # Step 5: Detect Outliers
            self.logger.info("=" * 60)
            self.logger.info("STEP 5: OUTLIER DETECTION")
            self.logger.info("=" * 60)
            
            step_timers['outliers'] = datetime.now()
            df_outliers = self.outlier_detector.detect_outliers(df_imputed)
            outlier_report = self.outlier_detector.get_outlier_report()
            outlier_report['duration_s'] = round(
                (datetime.now() - step_timers['outliers']).total_seconds(), 3)
            
            # Store sample anomaly rows for UI display (use df_imputed which has clean index)
            anomaly_idx = self.outlier_detector.outlier_indices
            if anomaly_idx:
                try:
                    outlier_report['anomaly_sample'] = df_imputed.iloc[
                        [i for i in anomaly_idx[:15] if i < len(df_imputed)]
                    ].to_dict('records')
                except Exception:
                    outlier_report['anomaly_sample'] = []
            pipeline_result['steps']['outliers'] = outlier_report
            
            # Handle outliers (flag strategy)
            df_processed = self.outlier_detector.handle_outliers(
                df_outliers,
                strategy=self.config.get('outlier_handling.strategy', 'flag')
            )
            
            if save_intermediate:
                save_data(df_processed, f"{output_path}/04_outliers.csv" if output_path else "data/processed/04_outliers.csv")
            
            # Step 6: Normalize
            self.logger.info("=" * 60)
            self.logger.info("STEP 6: DATA NORMALIZATION")
            self.logger.info("=" * 60)
            
            # Remove is_outlier BEFORE normalization — it is an integer flag, not a feature
            if 'is_outlier' in df_processed.columns:
                df_processed = df_processed.drop('is_outlier', axis=1)
            
            # Bug 3 & 4 fix:
            # Only scale truly continuous numeric columns.
            # Exclude columns that were label-encoded during imputation — they have already
            # been decoded back to strings, but any that remained numeric (e.g. balcony)
            # should NOT be scaled because they are discrete ordinal values.
            label_encoded = getattr(self.missing_handler, 'label_encoded_cols', [])
            discrete_cols = list(self.config.get('discrete_data.columns', {}).keys())
            skip_scaling = set(label_encoded) | set(discrete_cols)
            
            all_numeric_cols = df_processed.select_dtypes(include=['number']).columns.tolist()
            numeric_cols = [c for c in all_numeric_cols if c not in skip_scaling]
            
            if numeric_cols:
                # Fit scaler on a sub-DataFrame of only the columns to be scaled
                df_to_scale = df_processed[numeric_cols].copy()
                df_scaled, norm_params = self.normalizer.normalize_dataframe(
                    df_to_scale, preserve_original=False
                )
                # Write scaled values back in-place (no concat = no index mismatch)
                for col in numeric_cols:
                    df_processed[col] = df_scaled[col].values
                
                pipeline_result['steps']['normalization'] = self.normalizer.get_normalization_summary()
                self.logger.info(f"Scaled {len(numeric_cols)} continuous columns; "
                                 f"skipped {len(skip_scaling)} discrete/encoded columns")
            
            # Step 7: Quality Check
            self.logger.info("=" * 60)
            self.logger.info("STEP 7: DATA QUALITY MONITORING")
            self.logger.info("=" * 60)
            
            quality_report = self.quality_monitor.generate_quality_report(df_processed, 'processed_data')
            pipeline_result['steps']['quality'] = quality_report
            
            # Remove is_outlier column if present
            if 'is_outlier' in df_processed.columns:
                df_processed = df_processed.drop('is_outlier', axis=1)
            
            # Step 8: Load to Warehouse
            self.logger.info("=" * 60)
            self.logger.info("STEP 8: FINAL POST-PROCESSING & WAREHOUSE LOADING")
            self.logger.info("=" * 60)
            
            # --- APPLY INVERSE TRANSFORMATION ---
            # We revert scaled values to original forms for display and warehouse,
            # as scaling is strictly for intermediate ML consumption
            self.logger.info("Reverting normalized data to original scale...")
            df_processed = self.normalizer.inverse_transform_dataframe(df_processed)
            
            # --- APPLY DISCRETE DATA DOMAIN CONSTRAINTS ---
            discrete_columns_config = self.config.get('discrete_data.columns', {})
            if discrete_columns_config:
                self.logger.info("Applying final domain constraints for discrete count data...")
                discrete_handler = DiscreteDataHandler()
                df_processed = discrete_handler.apply_to_dataframe(
                    df_processed, discrete_columns_config, verbose=True
                )
            
            # Use from_config() so any backend (SQLite / MySQL / PostgreSQL)
            # is selected automatically based on config.yaml -> warehouse.backend
            warehouse_cfg = self.config.get('warehouse', {})
            self.warehouse = WarehouseLoader.from_config(warehouse_cfg)
            
            rows_loaded, rows_failed = self.warehouse.load_data(
                df_processed,
                warehouse_table,
                load_mode='replace'
            )
            
            pipeline_result['steps']['warehouse_loading'] = {
                'rows_loaded': rows_loaded,
                'rows_failed': rows_failed,
                'table_name': warehouse_table,
                'warehouse_path': warehouse_cfg.get('database_path', 'warehouse/warehouse.db')
            }
            
            # Save to output path if specified
            if output_path:
                Path(output_path).mkdir(parents=True, exist_ok=True)
                save_data(df_processed, f"{output_path}/final_output.csv")
            
            # Final status
            pipeline_result['status'] = 'completed'
            pipeline_result['total_time_seconds'] = (datetime.now() - step_start).total_seconds()
            pipeline_result['processed_data'] = df_processed  # Include the cleaned dataset in output
            
            # Log summary
            self.logger.info("=" * 60)
            self.logger.info("PIPELINE EXECUTION COMPLETED")
            self.logger.info("=" * 60)
            self.logger.info(f"Status: {pipeline_result['status']}")
            self.logger.info(f"Total time: {pipeline_result['total_time_seconds']:.2f} seconds")
            self.logger.info(f"Data quality score: {quality_report['quality_metrics']['overall']:.2f}%")
            self.logger.info(f"Rows loaded to warehouse: {rows_loaded}")
            
            return pipeline_result
        
        except Exception as e:
            self.logger.error(f"Pipeline execution failed: {e}")
            pipeline_result['status'] = 'failed'
            pipeline_result['error'] = str(e)
            return pipeline_result
        
        finally:
            if self.warehouse:
                self.warehouse.close()
    
    def _extract_data(self, input_data: Optional[pd.DataFrame], 
                     input_path: Optional[str]) -> pd.DataFrame:
        """Extract data from various sources"""
        if input_data is not None:
            self.logger.info(f"Using provided DataFrame: {input_data.shape}")
            return input_data
        
        elif input_path:
            if input_path.endswith('.csv'):
                self.extractor.extract_from_csv('input', input_path)
            elif input_path.endswith(('.xlsx', '.xls')):
                self.extractor.extract_from_excel('input', input_path)
            elif input_path.endswith('.json'):
                self.extractor.extract_from_json('input', input_path)
            else:
                raise ValueError(f"Unsupported file format: {input_path}")
            
            return self.extractor.get_extracted_data('input')
        
        else:
            raise ValueError("Either input_data or input_path must be provided")
    
    def get_pipeline_summary(self) -> Dict:
        """Get summary of pipeline execution"""
        return self.pipeline_log
    
    def close(self) -> None:
        """Close resources"""
        if self.warehouse:
            self.warehouse.close()


if __name__ == '__main__':
    # Example usage
    pipeline = IntelligentETLPipeline('config/config.yaml')
    
    # Prepare sample data and run
    # df_sample = pd.DataFrame({...})
    # results = pipeline.run(input_data=df_sample, output_path='output/')
    
    print("ETL Pipeline module loaded successfully!")
