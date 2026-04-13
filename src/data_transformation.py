"""
Data Transformation Module for the Data Processing Pipeline.
Handles feature engineering, filtering, aggregation, normalization, and encoding.
"""

import pandas as pd
import numpy as np
import logging

logger = logging.getLogger("DataPipeline")


class DataTransformer:
    """
    Class responsible for transforming and engineering features from cleaned data.
    """
    
    def __init__(self, config=None):
        """
        Initialize DataTransformer with optional configuration.
        
        Args:
            config: Configuration dictionary (optional)
        """
        self.config = config or {}
        self.transformation_config = self.config.get('transformation', {})
    
    def create_features(self, df, feature_configs=None):
        """
        Create new features based on configuration.
        
        Args:
            df: Input DataFrame
            feature_configs: List of feature configurations (default: from config)
        
        Returns:
            pd.DataFrame: DataFrame with new features
        """
        if feature_configs is None:
            feature_engineering = self.transformation_config.get('feature_engineering', {})
            if not feature_engineering.get('enabled', True):
                logger.info("Feature engineering disabled")
                return df
            feature_configs = feature_engineering.get('features', [])
        
        if not feature_configs:
            logger.info("No feature configurations provided")
            return df
        
        logger.info(f"Creating {len(feature_configs)} new features...")
        
        df_transformed = df.copy()
        features_created = 0
        
        for feature_config in feature_configs:
            try:
                feature_name = feature_config.get('name')
                feature_type = feature_config.get('type')
                source_column = feature_config.get('source_column')
                
                if not feature_name or not feature_type or not source_column:
                    logger.warning(f"Invalid feature config: {feature_config}")
                    continue
                
                if source_column not in df_transformed.columns:
                    logger.warning(f"Source column '{source_column}' not found, skipping feature '{feature_name}'")
                    continue
                
                # Datetime extraction
                if feature_type == 'datetime_extract':
                    extract_type = feature_config.get('extract', 'month')
                    
                    if not pd.api.types.is_datetime64_any_dtype(df_transformed[source_column]):
                        logger.warning(f"Column '{source_column}' is not datetime, cannot extract {extract_type}")
                        continue
                    
                    if extract_type == 'year':
                        df_transformed[feature_name] = df_transformed[source_column].dt.year
                    elif extract_type == 'month':
                        df_transformed[feature_name] = df_transformed[source_column].dt.month
                    elif extract_type == 'day':
                        df_transformed[feature_name] = df_transformed[source_column].dt.day
                    elif extract_type == 'dayofweek':
                        df_transformed[feature_name] = df_transformed[source_column].dt.dayofweek
                    elif extract_type == 'quarter':
                        df_transformed[feature_name] = df_transformed[source_column].dt.quarter
                    else:
                        logger.warning(f"Unknown extract type: {extract_type}")
                        continue
                    
                    logger.info(f"Created feature '{feature_name}' by extracting {extract_type} from '{source_column}'")
                    features_created += 1
                
                # Mathematical operations
                elif feature_type == 'math':
                    operation = feature_config.get('operation')
                    columns = feature_config.get('columns', [source_column])
                    
                    if operation == 'log':
                        df_transformed[feature_name] = np.log1p(df_transformed[source_column])
                    elif operation == 'sqrt':
                        df_transformed[feature_name] = np.sqrt(df_transformed[source_column])
                    elif operation == 'square':
                        df_transformed[feature_name] = df_transformed[source_column] ** 2
                    else:
                        logger.warning(f"Unknown math operation: {operation}")
                        continue
                    
                    logger.info(f"Created feature '{feature_name}' using {operation} on '{source_column}'")
                    features_created += 1
                
                # Binning
                elif feature_type == 'bin':
                    bins = feature_config.get('bins', 5)
                    labels = feature_config.get('labels')
                    
                    df_transformed[feature_name] = pd.cut(
                        df_transformed[source_column],
                        bins=bins,
                        labels=labels
                    )
                    
                    logger.info(f"Created feature '{feature_name}' by binning '{source_column}' into {bins} bins")
                    features_created += 1
                
                else:
                    logger.warning(f"Unknown feature type: {feature_type}")
            
            except Exception as e:
                logger.error(f"Error creating feature '{feature_name}': {e}")
        
        logger.info(f"Successfully created {features_created} features")
        return df_transformed
    
    def filter_data(self, df, conditions=None):
        """
        Filter DataFrame based on conditions.
        
        Args:
            df: Input DataFrame
            conditions: List of filter conditions (column, operator, value)
        
        Returns:
            pd.DataFrame: Filtered DataFrame
        """
        if not conditions:
            logger.info("No filter conditions provided")
            return df
        
        logger.info(f"Applying {len(conditions)} filter conditions...")
        
        df_filtered = df.copy()
        
        for condition in conditions:
            try:
                column = condition.get('column')
                operator = condition.get('operator')
                value = condition.get('value')
                
                if column not in df_filtered.columns:
                    logger.warning(f"Column '{column}' not found, skipping filter")
                    continue
                
                if operator == '==':
                    df_filtered = df_filtered[df_filtered[column] == value]
                elif operator == '!=':
                    df_filtered = df_filtered[df_filtered[column] != value]
                elif operator == '>':
                    df_filtered = df_filtered[df_filtered[column] > value]
                elif operator == '>=':
                    df_filtered = df_filtered[df_filtered[column] >= value]
                elif operator == '<':
                    df_filtered = df_filtered[df_filtered[column] < value]
                elif operator == '<=':
                    df_filtered = df_filtered[df_filtered[column] <= value]
                elif operator == 'in':
                    df_filtered = df_filtered[df_filtered[column].isin(value)]
                elif operator == 'notnull':
                    df_filtered = df_filtered[df_filtered[column].notna()]
                elif operator == 'isnull':
                    df_filtered = df_filtered[df_filtered[column].isna()]
                else:
                    logger.warning(f"Unknown operator: {operator}")
                    continue
                
                logger.info(f"Applied filter: {column} {operator} {value} (remaining: {len(df_filtered)} rows)")
            
            except Exception as e:
                logger.error(f"Error applying filter: {e}")
        
        return df_filtered
    
    def group_and_aggregate(self, df, group_cols, agg_funcs):
        """
        Group data and apply aggregation functions.
        
        Args:
            df: Input DataFrame
            group_cols: List of columns to group by
            agg_funcs: Dictionary of column -> aggregation function(s)
        
        Returns:
            pd.DataFrame: Aggregated DataFrame
        """
        logger.info(f"Grouping by {group_cols} and aggregating...")
        
        try:
            df_grouped = df.groupby(group_cols).agg(agg_funcs).reset_index()
            
            logger.info(f"Aggregation complete. Result shape: {df_grouped.shape}")
            
            return df_grouped
        
        except Exception as e:
            logger.error(f"Error during grouping and aggregation: {e}")
            raise
    
    def normalize_data(self, df, columns=None, method=None):
        """
        Normalize numeric columns.
        
        Args:
            df: Input DataFrame
            columns: List of columns to normalize (default: all numeric)
            method: 'minmax' or 'zscore' (default: from config)
        
        Returns:
            pd.DataFrame: DataFrame with normalized columns
        """
        normalization_config = self.transformation_config.get('normalization', {})
        
        if not normalization_config.get('enabled', False):
            logger.info("Normalization disabled")
            return df
        
        if method is None:
            method = normalization_config.get('method', 'minmax')
        
        if columns is None:
            columns = normalization_config.get('columns', [])
            if not columns:
                columns = df.select_dtypes(include=[np.number]).columns.tolist()
        
        logger.info(f"Normalizing {len(columns)} columns using {method} method...")
        
        df_normalized = df.copy()
        
        for column in columns:
            if column not in df_normalized.columns:
                logger.warning(f"Column '{column}' not found, skipping normalization")
                continue
            
            if not pd.api.types.is_numeric_dtype(df_normalized[column]):
                logger.warning(f"Column '{column}' is not numeric, skipping normalization")
                continue
            
            try:
                if method == 'minmax':
                    min_val = df_normalized[column].min()
                    max_val = df_normalized[column].max()
                    
                    if max_val == min_val:
                        logger.warning(f"Column '{column}' has constant value, skipping normalization")
                        continue
                    
                    df_normalized[f'{column}_normalized'] = (df_normalized[column] - min_val) / (max_val - min_val)
                
                elif method == 'zscore':
                    mean = df_normalized[column].mean()
                    std = df_normalized[column].std()
                    
                    if std == 0:
                        logger.warning(f"Column '{column}' has zero standard deviation, skipping normalization")
                        continue
                    
                    df_normalized[f'{column}_normalized'] = (df_normalized[column] - mean) / std
                
                else:
                    logger.warning(f"Unknown normalization method: {method}")
                    continue
                
                logger.info(f"Normalized column '{column}' using {method}")
            
            except Exception as e:
                logger.error(f"Error normalizing column '{column}': {e}")
        
        return df_normalized
    
    def encode_categorical(self, df, columns=None, method=None):
        """
        Encode categorical columns.
        
        Args:
            df: Input DataFrame
            columns: List of columns to encode (default: auto-detect)
            method: 'label' or 'onehot' (default: from config)
        
        Returns:
            pd.DataFrame: DataFrame with encoded columns
        """
        encoding_config = self.transformation_config.get('encoding', {})
        
        if not encoding_config.get('enabled', True):
            logger.info("Categorical encoding disabled")
            return df
        
        if method is None:
            method = encoding_config.get('method', 'label')
        
        if columns is None:
            columns = encoding_config.get('columns', [])
            if not columns:
                # Auto-detect categorical columns
                columns = df.select_dtypes(include=['object', 'category']).columns.tolist()
        
        if not columns:
            logger.info("No categorical columns to encode")
            return df
        
        logger.info(f"Encoding {len(columns)} categorical columns using {method} method...")
        
        df_encoded = df.copy()
        
        for column in columns:
            if column not in df_encoded.columns:
                logger.warning(f"Column '{column}' not found, skipping encoding")
                continue
            
            try:
                if method == 'label':
                    df_encoded[f'{column}_encoded'] = df_encoded[column].astype('category').cat.codes
                    logger.info(f"Label-encoded column '{column}'")
                
                elif method == 'onehot':
                    # One-hot encoding
                    dummies = pd.get_dummies(df_encoded[column], prefix=column, drop_first=True)
                    df_encoded = pd.concat([df_encoded, dummies], axis=1)
                    logger.info(f"One-hot encoded column '{column}' into {len(dummies.columns)} columns")
                
                else:
                    logger.warning(f"Unknown encoding method: {method}")
                    continue
            
            except Exception as e:
                logger.error(f"Error encoding column '{column}': {e}")
        
        return df_encoded
    
    def transform_data(self, df):
        """
        Execute complete data transformation pipeline.
        
        Args:
            df: Input DataFrame
        
        Returns:
            pd.DataFrame: Transformed DataFrame
        """
        logger.info("Starting data transformation pipeline...")
        
        # Step 1: Feature engineering
        df = self.create_features(df)
        
        # Step 2: Encode categorical variables
        df = self.encode_categorical(df)
        
        # Step 3: Normalization (if enabled)
        df = self.normalize_data(df)
        
        logger.info(f"Data transformation completed. Final shape: {df.shape}")
        
        return df
