# Implementation Guide - Intelligent ETL System

## Getting Started

### Installation

1. **Install Python 3.8+**
   ```bash
   # Check Python version
   python --version
   ```

2. **Create Virtual Environment**
   ```bash
   python -m venv venv
   
   # Activate (Windows)
   venv\Scripts\activate
   
   # Activate (Linux/Mac)
   source venv/bin/activate
   ```

3. **Install Dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Verify Installation**
   ```bash
   python -c "import pandas; import sklearn; print('Installation successful!')"
   ```

## Quick Start

### Running the Full Pipeline

```python
from src.etl_pipeline import IntelligentETLPipeline

# Initialize pipeline
pipeline = IntelligentETLPipeline(config_path='config/config.yaml')

# Run on sample data
result = pipeline.run(
    input_path='data/raw/customers.csv',
    output_path='data/processed',
    warehouse_table='customers_processed',
    save_intermediate=True
)

# Check results
print(f"Status: {result['status']}")
print(f"Quality Score: {result['steps']['quality']['quality_metrics']['overall']:.2f}%")
```

### Running Main Demo

```bash
python main.py
```

This will process all three sample datasets (customers, sales, products) and load them into the data warehouse.

## Module Usage Guide

### 1. Data Extraction

```python
from src.data_extractor import DataExtractor

extractor = DataExtractor()

# Extract from CSV
extractor.extract_from_csv('customers', 'data/raw/customers.csv')

# Get extracted data
df = extractor.get_extracted_data('customers')

# Extract from multiple sources
extractor.extract_from_csv('sales', 'data/raw/sales.csv')
extractor.extract_from_excel('products', 'data/raw/products.xlsx')

# Get all extracted data
all_data = extractor.extract_all()
```

### 2. Data Profiling

```python
from src.data_profiler import DataProfiler

profiler = DataProfiler(sample_size=1000)

# Profile DataFrame
profile = profiler.profile_dataframe(df)

# Get quality score
score = profiler.get_data_quality_score()

# Identify issues
issues = profiler.identify_data_issues()
```

### 3. Data Cleaning

```python
from src.data_cleaner import DataCleaner

cleaner = DataCleaner()

# Clean data with default operations
df_clean = cleaner.clean_dataframe(df)

# Clean with specific operations
df_clean = cleaner.clean_dataframe(
    df,
    operations=['duplicates', 'whitespace', 'case', 'missing']
)

# Format specific columns
df_clean = cleaner.format_emails(df_clean, 'Email')
df_clean = cleaner.format_dates(df_clean, 'Registration_Date')
```

### 4. Missing Value Handling

```python
from src.missing_value_handler import MissingValueHandler

handler = MissingValueHandler(method='knn', knn_neighbors=5)

# Analyze missing values
analysis = handler.analyze_missing_values(df)

# Impute missing values
df_imputed = handler.handle_missing_values(df, strategy='auto')

# Get imputation report
report = handler.get_missing_value_report()
```

### 5. Outlier Detection

```python
from src.outlier_detector import OutlierDetector

detector = OutlierDetector(method='isolation_forest', contamination=0.05)

# Detect outliers
df_outliers = detector.detect_outliers(df)

# Get outlier report
report = detector.get_outlier_report()

# Handle outliers (flag/remove/cap)
df_handled = detector.handle_outliers(df, strategy='cap')
```

### 6. Data Normalization

```python
from src.data_normalizer import DataNormalizer

normalizer = DataNormalizer(method='auto')

# Normalize numeric columns
df_normalized, params = normalizer.normalize_dataframe(df)

# Normalize specific column
normalized_col = normalizer.normalize_column(df['Price'], 'Price')

# Clip outliers
df_clipped, report = normalizer.clip_outliers(df, threshold=3.0)
```

### 7. Quality Monitoring

```python
from src.quality_monitor import QualityMonitor

monitor = QualityMonitor()

# Calculate quality metrics
metrics = monitor.calculate_quality_metrics(df, 'customers')

# Generate comprehensive report
report = monitor.generate_quality_report(df, 'customers')

# Get quality trend
trend = monitor.get_quality_trend()

# Export report
monitor.export_report(report, 'output/quality_report.json')
```

### 8. Warehouse Loading

```python
from src.warehouse_loader import WarehouseLoader

warehouse = WarehouseLoader('warehouse/warehouse.db')

# Create table schema
warehouse.create_warehouse_schema(df, 'customers')

# Load data
rows_loaded, rows_failed = warehouse.load_data(df, 'customers', load_mode='replace')

# List tables
tables = warehouse.list_tables()

# Query data
result = warehouse.execute_query("SELECT * FROM customers LIMIT 5")

warehouse.close()
```

## Configuration

Edit `config/config.yaml` to customize:

```yaml
# Missing value imputation
missing_values:
  method: knn  # knn, iterative, simple, drop
  knn_neighbors: 5

# Outlier detection
outlier_detection:
  method: isolation_forest  # isolation_forest, iqr, zscore
  contamination: 0.05

# Data normalization
normalization:
  method: auto  # auto, standard, robust, minmax

# Warehouse
warehouse:
  database_path: warehouse/warehouse.db
```

## Working with Your Data

### Processing Custom CSV File

```python
from src.etl_pipeline import IntelligentETLPipeline

pipeline = IntelligentETLPipeline()

# Process your file
result = pipeline.run(
    input_path='path/to/your/file.csv',
    output_path='output/',
    warehouse_table='your_table_name'
)

# Check quality
print(f"Data Quality Score: {result['steps']['quality']['quality_metrics']['overall']:.2f}%")
```

### Processing Multiple Files

```python
from src.data_extractor import DataExtractor

extractor = DataExtractor()

# Extract from multiple sources
files = ['file1.csv', 'file2.csv', 'file3.csv']

for file in files:
    extractor.extract_from_csv(file.replace('.csv', ''), file)

# Merge datasets
merged = extractor.merge_data('file1', 'file2', on='id')
```

## Understanding Output

### ETL Result Dictionary

```python
result = {
    'status': 'completed',  # Status of execution
    'steps': {
        'extraction': {...},        # Extraction details
        'profiling': {...},         # Data profile
        'cleaning': {...},          # Cleaning operations
        'imputation': {...},        # Missing value handling
        'outliers': {...},          # Outlier detection
        'normalization': {...},     # Normalization applied
        'quality': {...},           # Final quality metrics
        'warehouse_loading': {...}  # Warehouse loading
    },
    'total_time_seconds': 45.23
}
```

### Quality Report Structure

```python
{
    'dataset_name': 'customers',
    'quality_metrics': {
        'overall': 87.5,           # Overall quality score (0-100)
        'completeness': 95.2,      # % non-null values
        'validity': 90.1,          # Type validity
        'consistency': 85.3,       # Domain consistency
        'uniqueness': 92.0         # Non-duplicate %
    },
    'quality_issues': [],          # Identified issues
    'recommendations': []          # Suggestions for improvement
}
```

## Troubleshooting

### Issue: ModuleNotFoundError
**Solution**: Install dependencies
```bash
pip install -r requirements.txt
```

### Issue: File Not Found
**Solution**: Check file path against working directory
```bash
import os
print(os.getcwd())  # Print current directory
```

### Issue: Low Quality Score
**Solution**: Review recommendations in quality report
- Handle high null columns
- Investigate outliers
- Check data types

### Issue: Out of Memory
**Solution**: Process in batches
```python
from src.utils import batch_process

batch_results = batch_process(df, batch_size=10000, func=my_function)
```

## Performance Tips

1. **Sample data for testing**: Use `sample_size` parameter in profiler
2. **Enable parallel processing**: Set `max_workers` in config
3. **Use appropriate scaler**: `method='auto'` chooses best normalization
4. **Monitor quality continuously**: Enable monitoring in config
5. **Cache results**: Enable caching for repeated operations

## Next Steps

1. Try the demo: `python main.py`
2. Process your own data using quick start example
3. Customize configuration for your needs
4. Integrate into your data warehouse pipeline
5. Monitor quality metrics over time

## Support & Documentation

- **Main Documentation**: See `README.md`
- **Problem Statement**: `docs/01_PROBLEM_STATEMENT.md`
- **Literature Review**: `docs/02_LITERATURE_REVIEW.md`
- **Algorithms**: `docs/03_ALGORITHMS.md`
- **Source Code**: Python files in `src/` directory

## Example Workflow

```python
import pandas as pd
from src.etl_pipeline import IntelligentETLPipeline

# Create pipeline
pipeline = IntelligentETLPipeline('config/config.yaml')

# Read raw data
df = pd.read_csv('data/raw/customers.csv')

# Run complete ETL
result = pipeline.run(
    input_data=df,
    output_path='output/',
    warehouse_table='customers'
)

# Print summary
print("=" * 60)
print("ETL PIPELINE SUMMARY")
print("=" * 60)
print(f"Status: {result['status']}")
print(f"Rows Processed: {result['steps']['extraction']['rows']}")
print(f"Quality Score: {result['steps']['quality']['quality_metrics']['overall']:.2f}%")
print(f"Time Taken: {result['total_time_seconds']:.2f} seconds")
print("=" * 60)

# Close
pipeline.close()
```

---

For more information, refer to the comprehensive documentation in the `docs/` directory.
