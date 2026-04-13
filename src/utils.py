"""
Utility module for the Data Processing Pipeline.
Provides logging setup, configuration loading, and directory management.
"""

import logging
import json
import os
from pathlib import Path


def setup_logging(log_level=logging.INFO, log_file=None):
    """
    Setup logging configuration with timestamps and appropriate formatting.
    
    Args:
        log_level: Logging level (default: INFO)
        log_file: Optional log file path
    
    Returns:
        logging.Logger: Configured logger instance
    """
    logger = logging.getLogger("DataPipeline")
    logger.setLevel(log_level)
    
    # Prevent duplicate handlers
    if logger.handlers:
        return logger
    
    # Create formatter
    formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    
    # Console handler
    console_handler = logging.StreamHandler()
    console_handler.setLevel(log_level)
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)
    
    # File handler (optional)
    if log_file:
        file_handler = logging.FileHandler(log_file)
        file_handler.setLevel(log_level)
        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)
    
    return logger


def load_config(config_path):
    """
    Load configuration from JSON file.
    
    Args:
        config_path: Path to config.json file
    
    Returns:
        dict: Configuration dictionary
    
    Raises:
        FileNotFoundError: If config file doesn't exist
        json.JSONDecodeError: If config file is invalid JSON
    """
    try:
        with open(config_path, 'r', encoding='utf-8') as f:
            config = json.load(f)
        return config
    except FileNotFoundError:
        raise FileNotFoundError(f"Configuration file not found: {config_path}")
    except json.JSONDecodeError as e:
        raise json.JSONDecodeError(f"Invalid JSON in config file: {e.msg}", e.doc, e.pos)


def validate_directories(config):
    """
    Validate and create necessary directories based on configuration.
    
    Args:
        config: Configuration dictionary
    """
    paths = config.get('paths', {})
    
    for dir_key, dir_path in paths.items():
        if not os.path.exists(dir_path):
            os.makedirs(dir_path, exist_ok=True)


def get_file_extension(file_path):
    """
    Get file extension from file path.
    
    Args:
        file_path: Path to file
    
    Returns:
        str: File extension (e.g., '.csv')
    """
    return Path(file_path).suffix.lower()


def validate_file_exists(file_path):
    """
    Validate that a file exists.
    
    Args:
        file_path: Path to file
    
    Returns:
        bool: True if file exists
    
    Raises:
        FileNotFoundError: If file doesn't exist
    """
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"File not found: {file_path}")
    return True


def format_file_size(size_bytes):
    """
    Format file size in bytes to human-readable format.
    
    Args:
        size_bytes: File size in bytes
    
    Returns:
        str: Human-readable file size
    """
    if size_bytes < 1024:
        return f"{size_bytes} B"
    elif size_bytes < 1024 ** 2:
        return f"{size_bytes / 1024:.2f} KB"
    elif size_bytes < 1024 ** 3:
        return f"{size_bytes / (1024 ** 2):.2f} MB"
    else:
        return f"{size_bytes / (1024 ** 3):.2f} GB"
