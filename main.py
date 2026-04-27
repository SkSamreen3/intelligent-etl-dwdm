"""
Main Entry Point for Intelligent ETL Pipeline
Demonstrates how to use the ETL system
"""

import pandas as pd
from pathlib import Path
from src.etl_pipeline import IntelligentETLPipeline
from src.utils import setup_logging


def main():
    """Main execution function"""
    
    # Setup logging
    logger = setup_logging('logs/etl.log', 'INFO')
    logger.info("Starting Intelligent ETL Pipeline...")
    
    # Initialize pipeline
    pipeline = IntelligentETLPipeline(config_path='config/config.yaml')
    
    # Run ETL for customers data
    logger.info("\n" + "=" * 70)
    logger.info("PROCESSING CUSTOMERS DATA")
    logger.info("=" * 70)
    
    result_customers = pipeline.run(
        input_path='data/raw/customers.csv',
        output_path='data/processed',
        warehouse_table='customers_processed',
        save_intermediate=True
    )
    
    logger.info(f"Customers ETL Status: {result_customers['status']}")
    if result_customers['status'] == 'completed':
        logger.info(f"Quality Score: {result_customers['steps']['quality']['quality_metrics']['overall']:.2f}%")
    
    # Run ETL for sales data
    logger.info("\n" + "=" * 70)
    logger.info("PROCESSING SALES DATA")
    logger.info("=" * 70)
    
    result_sales = pipeline.run(
        input_path='data/raw/sales.csv',
        output_path='data/processed',
        warehouse_table='sales_processed',
        save_intermediate=True
    )
    
    logger.info(f"Sales ETL Status: {result_sales['status']}")
    if result_sales['status'] == 'completed':
        logger.info(f"Quality Score: {result_sales['steps']['quality']['quality_metrics']['overall']:.2f}%")
    
    # Run ETL for products data
    logger.info("\n" + "=" * 70)
    logger.info("PROCESSING PRODUCTS DATA")
    logger.info("=" * 70)
    
    result_products = pipeline.run(
        input_path='data/raw/products.csv',
        output_path='data/processed',
        warehouse_table='products_processed',
        save_intermediate=True
    )
    
    logger.info(f"Products ETL Status: {result_products['status']}")
    if result_products['status'] == 'completed':
        logger.info(f"Quality Score: {result_products['steps']['quality']['quality_metrics']['overall']:.2f}%")
    
    # Summary
    logger.info("\n" + "=" * 70)
    logger.info("ETL PIPELINE EXECUTION SUMMARY")
    logger.info("=" * 70)
    
    logger.info(f"Customers - Status: {result_customers['status']}, Time: {result_customers.get('total_time_seconds', 0):.2f}s")
    logger.info(f"Sales     - Status: {result_sales['status']}, Time: {result_sales.get('total_time_seconds', 0):.2f}s")
    logger.info(f"Products  - Status: {result_products['status']}, Time: {result_products.get('total_time_seconds', 0):.2f}s")
    
    logger.info("\nDatasets have been processed and loaded into warehouse!")
    logger.info("Location: warehouse/warehouse.db")
    logger.info("Tables: customers_processed, sales_processed, products_processed")
    
    # Close pipeline
    pipeline.close()


def run_custom_etl(input_file, output_table):
    """
    Run ETL on a custom input file
    
    Parameters:
    -----------
    input_file : str
        Path to input CSV file
    output_table : str
        Name of output warehouse table
    """
    logger = setup_logging('logs/etl.log', 'INFO')
    
    pipeline = IntelligentETLPipeline('config/config.yaml')
    
    logger.info(f"\nRunning custom ETL for: {input_file}")
    logger.info(f"Output table: {output_table}")
    
    result = pipeline.run(
        input_path=input_file,
        output_path='data/processed',
        warehouse_table=output_table,
        save_intermediate=True
    )
    
    logger.info(f"\nETL Result: {result['status']}")
    if result['status'] == 'completed':
        logger.info(f"Quality Score: {result['steps']['quality']['quality_metrics']['overall']:.2f}%")
        logger.info(f"Execution Time: {result['total_time_seconds']:.2f} seconds")
    
    pipeline.close()


if __name__ == '__main__':
    # Run main demo
    main()
    
    # Uncomment to run custom ETL on a file
    # run_custom_etl('path/to/custom/data.csv', 'custom_table')
