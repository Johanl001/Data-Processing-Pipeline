"""
Data Cleaning Module for the Data Processing Pipeline.
Handles missing values, duplicates, column standardization, and data type corrections.
"""

import pandas as pd
import numpy as np
import logging
import re

logger = logging.getLogger("DataPipeline")


class DataCleaner:
    """
    Class responsible for cleaning and preprocessing raw data.
    """
    
    def __init__(self, config=None):
        """
        Initialize DataCleaner with optional configuration.
        
        Args:
            config: Configuration dictionary (optional)
        """
        self.config = config or {}
        self.cleaning_config = self.config.get('cleaning', {})
    
    def standardize_columns(self, df):
        """
        Standardize column names: lowercase, replace spaces/special chars with underscores.
        
        Args:
            df: Input DataFrame
        
        Returns:
            pd.DataFrame: DataFrame with standardized column names
        """
        if not self.cleaning_config.get('standardize_columns', True):
            logger.info("Column standardization disabled")
            return df
        
        logger.info("Standardizing column names...")
        
        original_cols = df.columns.tolist()
        
        # Standardize: lowercase, replace spaces and special characters with underscores
        df.columns = [
            re.sub(r'[^a-z0-9_]', '_', col.lower().strip())
            for col in df.columns
        ]
        
        # Remove consecutive underscores
        df.columns = [re.sub(r'_+', '_', col).strip('_') for col in df.columns]
        
        new_cols = df.columns.tolist()
        
        # Log changes
        changed = sum(1 for old, new in zip(original_cols, new_cols) if old != new)
        logger.info(f"Standardized {changed} column names")
        
        return df
    
    def handle_missing_values(self, df, strategy=None, fill_method=None):
        """
        Handle missing values based on specified strategy.
        
        Args:
            df: Input DataFrame
            strategy: 'drop' or 'fill' (default: from config)
            fill_method: 'mean', 'median', 'mode', or 'forward' (default: from config)
        
        Returns:
            pd.DataFrame: DataFrame with handled missing values
        """
        if strategy is None:
            strategy = self.cleaning_config.get('missing_value_strategy', 'fill')
        if fill_method is None:
            fill_method = self.cleaning_config.get('missing_value_fill_method', 'median')
        
        missing_before = df.isnull().sum().sum()
        
        if missing_before == 0:
            logger.info("No missing values found")
            return df
        
        logger.info(f"Handling {missing_before} missing values using strategy: {strategy}")
        
        try:
            if strategy == 'drop':
                # Drop rows with any missing values
                df_cleaned = df.dropna()
                dropped_rows = len(df) - len(df_cleaned)
                logger.info(f"Dropped {dropped_rows} rows with missing values")
                
            elif strategy == 'fill':
                df_cleaned = df.copy()
                
                for column in df_cleaned.columns:
                    missing_count = df_cleaned[column].isnull().sum()
                    if missing_count == 0:
                        continue
                    
                    # Choose fill method based on data type
                    if pd.api.types.is_numeric_dtype(df_cleaned[column]):
                        if fill_method == 'mean':
                            fill_value = df_cleaned[column].mean()
                        elif fill_method == 'median':
                            fill_value = df_cleaned[column].median()
                        else:
                            fill_value = df_cleaned[column].median()
                        
                        df_cleaned[column].fillna(fill_value, inplace=True)
                        logger.info(f"Filled {missing_count} missing values in '{column}' with {fill_method} ({fill_value:.2f})")
                        
                    elif pd.api.types.is_categorical_dtype(df_cleaned[column]) or df_cleaned[column].dtype == 'object':
                        if fill_method == 'mode':
                            fill_value = df_cleaned[column].mode()[0] if not df_cleaned[column].mode().empty else 'Unknown'
                        else:
                            fill_value = df_cleaned[column].mode()[0] if not df_cleaned[column].mode().empty else 'Unknown'
                        
                        df_cleaned[column].fillna(fill_value, inplace=True)
                        logger.info(f"Filled {missing_count} missing values in '{column}' with mode ({fill_value})")
                        
                    elif pd.api.types.is_datetime64_any_dtype(df_cleaned[column]):
                        df_cleaned[column].fillna(method='ffill', inplace=True)
                        logger.info(f"Forward-filled {missing_count} missing values in '{column}'")
            
            else:
                raise ValueError(f"Unknown strategy: {strategy}. Use 'drop' or 'fill'")
            
            missing_after = df_cleaned.isnull().sum().sum()
            logger.info(f"Missing values after cleaning: {missing_after}")
            
            return df_cleaned
            
        except Exception as e:
            logger.error(f"Error handling missing values: {e}")
            raise
    
    def remove_duplicates(self, df):
        """
        Remove duplicate rows from DataFrame.
        
        Args:
            df: Input DataFrame
        
        Returns:
            pd.DataFrame: DataFrame without duplicates
        """
        if not self.cleaning_config.get('remove_duplicates', True):
            logger.info("Duplicate removal disabled")
            return df
        
        original_count = len(df)
        duplicates = df.duplicated().sum()
        
        if duplicates == 0:
            logger.info("No duplicate rows found")
            return df
        
        logger.info(f"Removing {duplicates} duplicate rows...")
        
        df_cleaned = df.drop_duplicates().reset_index(drop=True)
        
        removed_count = original_count - len(df_cleaned)
        logger.info(f"Removed {removed_count} duplicate rows. Remaining: {len(df_cleaned)} rows")
        
        return df_cleaned
    
    def fix_data_types(self, df):
        """
        Automatically detect and fix data types for columns.
        
        Args:
            df: Input DataFrame
        
        Returns:
            pd.DataFrame: DataFrame with corrected data types
        """
        if not self.cleaning_config.get('fix_data_types', True):
            logger.info("Data type fixing disabled")
            return df
        
        logger.info("Fixing data types...")
        
        df_fixed = df.copy()
        changes_made = 0
        
        for column in df_fixed.columns:
            original_dtype = df_fixed[column].dtype
            
            # Try to convert to datetime
            if df_fixed[column].dtype == 'object':
                try:
                    # Check if column contains date-like strings
                    sample = df_fixed[column].dropna().head(10)
                    if any(pd.to_datetime(sample, errors='coerce').notna().sum() > len(sample) * 0.5):
                        df_fixed[column] = pd.to_datetime(df_fixed[column], errors='coerce')
                        if df_fixed[column].dtype != original_dtype:
                            logger.info(f"Converted '{column}' from {original_dtype} to datetime")
                            changes_made += 1
                            continue
                except:
                    pass
            
            # Try to convert to numeric
            if df_fixed[column].dtype == 'object':
                try:
                    # Check if column can be converted to numeric
                    numeric_converted = pd.to_numeric(df_fixed[column], errors='coerce')
                    if numeric_converted.notna().sum() > len(df_fixed[column]) * 0.7:
                        df_fixed[column] = numeric_converted
                        if df_fixed[column].dtype != original_dtype:
                            logger.info(f"Converted '{column}' from {original_dtype} to numeric")
                            changes_made += 1
                except:
                    pass
        
        if changes_made == 0:
            logger.info("No data type conversions needed")
        else:
            logger.info(f"Fixed data types for {changes_made} columns")
        
        return df_fixed
    
    def detect_outliers(self, df, method='iqr', columns=None):
        """
        Detect outliers in numeric columns.
        
        Args:
            df: Input DataFrame
            method: 'iqr' or 'zscore'
            columns: List of columns to check (default: all numeric)
        
        Returns:
            dict: Dictionary with outlier information per column
        """
        outlier_config = self.cleaning_config.get('outlier_detection', {})
        
        if not outlier_config.get('enabled', False):
            logger.info("Outlier detection disabled")
            return {}
        
        method = outlier_config.get('method', method)
        
        if columns is None:
            columns = df.select_dtypes(include=[np.number]).columns.tolist()
        
        logger.info(f"Detecting outliers using {method} method in {len(columns)} columns...")
        
        outliers = {}
        
        for column in columns:
            if column not in df.columns:
                continue
            
            if not pd.api.types.is_numeric_dtype(df[column]):
                continue
            
            try:
                if method == 'iqr':
                    Q1 = df[column].quantile(0.25)
                    Q3 = df[column].quantile(0.75)
                    IQR = Q3 - Q1
                    lower_bound = Q1 - 1.5 * IQR
                    upper_bound = Q3 + 1.5 * IQR
                    
                    outlier_mask = (df[column] < lower_bound) | (df[column] > upper_bound)
                    outlier_count = outlier_mask.sum()
                    
                    if outlier_count > 0:
                        outliers[column] = {
                            'count': int(outlier_count),
                            'percentage': float(outlier_count / len(df) * 100),
                            'lower_bound': float(lower_bound),
                            'upper_bound': float(upper_bound)
                        }
                        logger.info(f"Column '{column}': {outlier_count} outliers detected ({outliers[column]['percentage']:.2f}%)")
                
                elif method == 'zscore':
                    z_scores = np.abs((df[column] - df[column].mean()) / df[column].std())
                    outlier_mask = z_scores > 3
                    outlier_count = outlier_mask.sum()
                    
                    if outlier_count > 0:
                        outliers[column] = {
                            'count': int(outlier_count),
                            'percentage': float(outlier_count / len(df) * 100),
                            'method': 'zscore'
                        }
                        logger.info(f"Column '{column}': {outlier_count} outliers detected ({outliers[column]['percentage']:.2f}%)")
            
            except Exception as e:
                logger.warning(f"Could not detect outliers in '{column}': {e}")
        
        if not outliers:
            logger.info("No outliers detected")
        else:
            logger.info(f"Outliers detected in {len(outliers)} columns")
        
        return outliers
    
    def clean_data(self, df):
        """
        Execute complete data cleaning pipeline.
        
        Args:
            df: Input DataFrame
        
        Returns:
            pd.DataFrame: Cleaned DataFrame
        """
        logger.info("Starting data cleaning pipeline...")
        
        # Step 1: Standardize columns
        df = self.standardize_columns(df)
        
        # Step 2: Remove duplicates
        df = self.remove_duplicates(df)
        
        # Step 3: Fix data types
        df = self.fix_data_types(df)
        
        # Step 4: Handle missing values
        df = self.handle_missing_values(df)
        
        # Step 5: Detect outliers (informational only)
        outliers = self.detect_outliers(df)
        
        logger.info(f"Data cleaning completed. Final shape: {df.shape}")
        
        return df, outliers
