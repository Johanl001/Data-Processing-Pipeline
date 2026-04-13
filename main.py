"""
Main Pipeline Orchestrator for the Data Processing Pipeline.
Executes the complete data pipeline: ingestion → cleaning → transformation → analysis → reporting.
"""

import argparse
import sys
import os
import logging
from datetime import datetime

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from src.utils import setup_logging, load_config, validate_directories
from src.data_ingestion import DataIngestion
from src.data_cleaning import DataCleaner
from src.data_transformation import DataTransformer
from src.data_analysis import DataAnalyzer, DataVisualizer
from src.reporting import ReportGenerator


def parse_arguments():
    """
    Parse command-line arguments.
    
    Returns:
        argparse.Namespace: Parsed arguments
    """
    parser = argparse.ArgumentParser(
        description='Data Processing Pipeline - End-to-end data processing and analysis',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Run pipeline with default config
  python main.py --input data/raw/sample.csv
  
  # Run pipeline with custom config
  python main.py --input data/raw/sample.csv --config config/config.json
  
  # Run pipeline and save processed data
  python main.py --input data/raw/data.xlsx --output output/processed/result.csv
        """
    )
    
    parser.add_argument(
        '--input', '-i',
        type=str,
        required=True,
        help='Path to input data file (CSV or Excel)'
    )
    
    parser.add_argument(
        '--config', '-c',
        type=str,
        default='config/config.json',
        help='Path to configuration file (default: config/config.json)'
    )
    
    parser.add_argument(
        '--output', '-o',
        type=str,
        default=None,
        help='Path to save processed data (optional)'
    )
    
    parser.add_argument(
        '--log-level',
        type=str,
        default='INFO',
        choices=['DEBUG', 'INFO', 'WARNING', 'ERROR'],
        help='Logging level (default: INFO)'
    )
    
    parser.add_argument(
        '--log-file',
        type=str,
        default=None,
        help='Path to log file (optional)'
    )
    
    return parser.parse_args()


def run_pipeline(input_file, config_path, output_file=None):
    """
    Execute the complete data processing pipeline.
    
    Args:
        input_file: Path to input data file
        config_path: Path to configuration file
        output_file: Optional path to save processed data
    
    Returns:
        dict: Pipeline execution results
    """
    # Setup logging
    log_level = getattr(logging, 'INFO')
    logger = setup_logging(log_level=log_level, log_file='pipeline.log')
    
    logger.info("=" * 80)
    logger.info("DATA PROCESSING PIPELINE - STARTING")
    logger.info("=" * 80)
    logger.info(f"Start time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    logger.info(f"Input file: {input_file}")
    logger.info(f"Config file: {config_path}")
    
    pipeline_results = {
        'success': False,
        'stages_completed': [],
        'errors': [],
        'output_files': []
    }
    
    try:
        # Load configuration
        logger.info("\n" + "=" * 80)
        logger.info("STAGE 0: Loading Configuration")
        logger.info("=" * 80)
        
        config = load_config(config_path)
        validate_directories(config)
        logger.info("Configuration loaded successfully")
        
        # Initialize pipeline components
        ingestion = DataIngestion(config)
        cleaner = DataCleaner(config)
        transformer = DataTransformer(config)
        analyzer = DataAnalyzer(config)
        visualizer = DataVisualizer(config)
        reporter = ReportGenerator(config)
        
        # Stage 1: Data Ingestion
        logger.info("\n" + "=" * 80)
        logger.info("STAGE 1: Data Ingestion")
        logger.info("=" * 80)
        
        raw_df = ingestion.load_data(input_file)
        pipeline_results['stages_completed'].append('ingestion')
        logger.info(f"[OK] Data ingestion completed: {raw_df.shape[0]} rows, {raw_df.shape[1]} columns")
        
        # Stage 2: Data Cleaning
        logger.info("\n" + "=" * 80)
        logger.info("STAGE 2: Data Cleaning")
        logger.info("=" * 80)
        
        cleaned_df, outliers = cleaner.clean_data(raw_df)
        pipeline_results['stages_completed'].append('cleaning')
        logger.info(f"[OK] Data cleaning completed: {cleaned_df.shape[0]} rows, {cleaned_df.shape[1]} columns")
        
        if outliers:
            logger.info(f"  Outliers detected in {len(outliers)} columns")
        
        # Stage 3: Data Transformation
        logger.info("\n" + "=" * 80)
        logger.info("STAGE 3: Data Transformation")
        logger.info("=" * 80)
        
        transformed_df = transformer.transform_data(cleaned_df)
        pipeline_results['stages_completed'].append('transformation')
        logger.info(f"[OK] Data transformation completed: {transformed_df.shape[0]} rows, {transformed_df.shape[1]} columns")
        
        # Save processed data
        processed_data_dir = config.get('paths', {}).get('processed_data_dir', 'data/processed')
        input_basename = os.path.splitext(os.path.basename(input_file))[0]
        processed_file = os.path.join(processed_data_dir, f'{input_basename}_processed.csv')
        
        transformed_df.to_csv(processed_file, index=False)
        pipeline_results['output_files'].append(processed_file)
        logger.info(f"[OK] Processed data saved: {processed_file}")
        
        # Save to custom output path if specified
        if output_file:
            os.makedirs(os.path.dirname(output_file), exist_ok=True)
            transformed_df.to_csv(output_file, index=False)
            pipeline_results['output_files'].append(output_file)
            logger.info(f"[OK] Processed data saved to custom location: {output_file}")
        
        # Stage 4: Data Analysis
        logger.info("\n" + "=" * 80)
        logger.info("STAGE 4: Data Analysis")
        logger.info("=" * 80)
        
        analysis_results = analyzer.analyze_data(transformed_df)
        pipeline_results['stages_completed'].append('analysis')
        logger.info("[OK] Data analysis completed")
        
        # Stage 5: Visualization
        logger.info("\n" + "=" * 80)
        logger.info("STAGE 5: Visualization")
        logger.info("=" * 80)
        
        visuals_dir = config.get('paths', {}).get('visuals_dir', 'output/visuals')
        visualization_paths = visualizer.generate_all_visualizations(transformed_df, visuals_dir)
        pipeline_results['stages_completed'].append('visualization')
        pipeline_results['output_files'].extend(visualization_paths)
        logger.info(f"[OK] Generated {len(visualization_paths)} visualizations")
        
        # Stage 6: Reporting
        logger.info("\n" + "=" * 80)
        logger.info("STAGE 6: Reporting")
        logger.info("=" * 80)
        
        reports_dir = config.get('paths', {}).get('reports_dir', 'output/reports')
        report_path = reporter.generate_report(analysis_results, visualization_paths)
        
        if report_path:
            pipeline_results['stages_completed'].append('reporting')
            pipeline_results['output_files'].append(report_path)
            logger.info(f"[OK] Report generated: {report_path}")
        
        # Pipeline completed successfully
        pipeline_results['success'] = True
        pipeline_results['end_time'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        
        logger.info("\n" + "=" * 80)
        logger.info("PIPELINE EXECUTION COMPLETED SUCCESSFULLY")
        logger.info("=" * 80)
        logger.info(f"End time: {pipeline_results['end_time']}")
        logger.info(f"Stages completed: {len(pipeline_results['stages_completed'])}/6")
        logger.info(f"Output files generated: {len(pipeline_results['output_files'])}")
        logger.info("=" * 80)
        
        return pipeline_results
    
    except FileNotFoundError as e:
        logger.error(f"\n❌ Pipeline failed: File not found - {e}")
        pipeline_results['errors'].append(str(e))
        return pipeline_results
    
    except ValueError as e:
        logger.error(f"\n❌ Pipeline failed: Invalid value - {e}")
        pipeline_results['errors'].append(str(e))
        return pipeline_results
    
    except Exception as e:
        logger.error(f"\n❌ Pipeline failed with unexpected error: {e}", exc_info=True)
        pipeline_results['errors'].append(str(e))
        return pipeline_results


def main():
    """Main entry point for the pipeline."""
    args = parse_arguments()
    
    # Run pipeline
    results = run_pipeline(
        input_file=args.input,
        config_path=args.config,
        output_file=args.output
    )
    
    # Exit with appropriate code
    if results['success']:
        print("\n[SUCCESS] Pipeline completed successfully!")
        print(f"📊 Stages completed: {', '.join(results['stages_completed'])}")
        print(f"📁 Output files: {len(results['output_files'])}")
        for output_file in results['output_files']:
            print(f"   - {output_file}")
        sys.exit(0)
    else:
        print("\n[ERROR] Pipeline failed!")
        if results['errors']:
            print("Errors:")
            for error in results['errors']:
                print(f"   - {error}")
        sys.exit(1)


if __name__ == '__main__':
    main()
