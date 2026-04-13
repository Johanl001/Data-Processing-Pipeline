"""
Data Ingestion Module for the Data Processing Pipeline.
Handles loading data from various file formats with error handling and validation.
"""

import pandas as pd
import os
import logging
from src.utils import get_file_extension, validate_file_exists, format_file_size

logger = logging.getLogger("DataPipeline")


class DataIngestion:
    """
    Class responsible for ingesting data from various file formats.
    Supports CSV and Excel files with comprehensive error handling.
    """
    
    def __init__(self, config=None):
        """
        Initialize DataIngestion with optional configuration.
        
        Args:
            config: Configuration dictionary (optional)
        """
        self.config = config or {}
        self.default_encoding = self.config.get('ingestion', {}).get('default_encoding', 'utf-8')
        self.supported_formats = self.config.get('ingestion', {}).get('supported_formats', ['.csv', '.xlsx', '.xls'])
    
    def load_csv(self, file_path, encoding=None):
        """
        Load data from a CSV file.
        
        Args:
            file_path: Path to the CSV file
            encoding: File encoding (default: from config or utf-8)
        
        Returns:
            pd.DataFrame: Loaded DataFrame
        
        Raises:
            FileNotFoundError: If file doesn't exist
            ValueError: If file format is not supported
            Exception: For other loading errors
        """
        try:
            validate_file_exists(file_path)
            
            # Validate file extension
            ext = get_file_extension(file_path)
            if ext != '.csv':
                raise ValueError(f"Expected CSV file, got {ext}")
            
            # Get file size for logging
            file_size = os.path.getsize(file_path)
            logger.info(f"Loading CSV file: {file_path} ({format_file_size(file_size)})")
            
            # Load CSV with error handling
            encoding = encoding or self.default_encoding
            df = pd.read_csv(file_path, encoding=encoding)
            
            logger.info(f"Successfully loaded {df.shape[0]} rows and {df.shape[1]} columns")
            
            # Basic validation
            self.validate_data(df)
            
            return df
            
        except FileNotFoundError as e:
            logger.error(f"File not found: {file_path}")
            raise
        except pd.errors.EmptyDataError:
            logger.error(f"File is empty: {file_path}")
            raise ValueError(f"File is empty: {file_path}")
        except pd.errors.ParserError as e:
            logger.error(f"Error parsing CSV file: {e}")
            raise ValueError(f"Error parsing CSV file: {e}")
        except Exception as e:
            logger.error(f"Unexpected error loading CSV: {e}")
            raise
    
    def load_excel(self, file_path, sheet_name=0):
        """
        Load data from an Excel file.
        
        Args:
            file_path: Path to the Excel file
            sheet_name: Sheet name or index (default: first sheet)
        
        Returns:
            pd.DataFrame: Loaded DataFrame
        
        Raises:
            FileNotFoundError: If file doesn't exist
            ValueError: If file format is not supported
            Exception: For other loading errors
        """
        try:
            validate_file_exists(file_path)
            
            # Validate file extension
            ext = get_file_extension(file_path)
            if ext not in ['.xlsx', '.xls']:
                raise ValueError(f"Expected Excel file, got {ext}")
            
            # Get file size for logging
            file_size = os.path.getsize(file_path)
            logger.info(f"Loading Excel file: {file_path} ({format_file_size(file_size)})")
            
            # Load Excel file
            df = pd.read_excel(file_path, sheet_name=sheet_name, engine='openpyxl' if ext == '.xlsx' else 'xlrd')
            
            logger.info(f"Successfully loaded {df.shape[0]} rows and {df.shape[1]} columns from sheet '{sheet_name}'")
            
            # Basic validation
            self.validate_data(df)
            
            return df
            
        except FileNotFoundError as e:
            logger.error(f"File not found: {file_path}")
            raise
        except ValueError as e:
            logger.error(str(e))
            raise
        except Exception as e:
            logger.error(f"Unexpected error loading Excel file: {e}")
            raise
    
    def auto_detect_format(self, file_path):
        """
        Auto-detect file format and load data accordingly.
        
        Args:
            file_path: Path to the data file
        
        Returns:
            pd.DataFrame: Loaded DataFrame
        """
        try:
            validate_file_exists(file_path)
            
            ext = get_file_extension(file_path)
            logger.info(f"Auto-detected file format: {ext}")
            
            if ext == '.csv':
                return self.load_csv(file_path)
            elif ext in ['.xlsx', '.xls']:
                return self.load_excel(file_path)
            else:
                raise ValueError(f"Unsupported file format: {ext}. Supported formats: {self.supported_formats}")
                
        except Exception as e:
            logger.error(f"Error auto-detecting format: {e}")
            raise
    
    def validate_data(self, df):
        """
        Perform basic validation on the loaded DataFrame.
        
        Args:
            df: DataFrame to validate
        
        Returns:
            bool: True if validation passes
        
        Raises:
            ValueError: If validation fails
        """
        if df.empty:
            raise ValueError("Loaded DataFrame is empty")
        
        if df.shape[0] == 0:
            logger.warning("DataFrame has 0 rows")
        
        if df.shape[1] == 0:
            raise ValueError("DataFrame has 0 columns")
        
        # Check for completely empty columns
        empty_cols = df.columns[df.isnull().all()].tolist()
        if empty_cols:
            logger.warning(f"Completely empty columns detected: {empty_cols}")
        
        logger.info(f"Data validation passed: {df.shape[0]} rows, {df.shape[1]} columns")
        return True
    
    def load_data(self, file_path, **kwargs):
        """
        Universal data loading method that auto-detects format.
        
        Args:
            file_path: Path to the data file
            **kwargs: Additional arguments passed to specific loaders
        
        Returns:
            pd.DataFrame: Loaded DataFrame
        """
        return self.auto_detect_format(file_path)
