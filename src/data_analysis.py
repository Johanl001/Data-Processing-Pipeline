"""
Data Analysis and Visualization Module for the Data Processing Pipeline.
Performs statistical analysis, generates insights, and creates visualizations.
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import logging
import os
from datetime import datetime

logger = logging.getLogger("DataPipeline")


class DataAnalyzer:
    """
    Class responsible for analyzing data and generating statistical insights.
    """
    
    def __init__(self, config=None):
        """
        Initialize DataAnalyzer with optional configuration.
        
        Args:
            config: Configuration dictionary (optional)
        """
        self.config = config or {}
        self.analysis_config = self.config.get('analysis', {})
    
    def summary_statistics(self, df):
        """
        Generate comprehensive summary statistics.
        
        Args:
            df: Input DataFrame
        
        Returns:
            dict: Summary statistics
        """
        if not self.analysis_config.get('summary_statistics', True):
            logger.info("Summary statistics disabled")
            return {}
        
        logger.info("Generating summary statistics...")
        
        stats = {
            'shape': df.shape,
            'columns': df.columns.tolist(),
            'dtypes': df.dtypes.to_dict(),
            'numeric_summary': {},
            'categorical_summary': {},
            'missing_values': df.isnull().sum().to_dict(),
            'memory_usage': df.memory_usage(deep=True).sum()
        }
        
        # Numeric columns summary
        numeric_cols = df.select_dtypes(include=[np.number]).columns
        if len(numeric_cols) > 0:
            stats['numeric_summary'] = df[numeric_cols].describe().to_dict()
        
        # Categorical columns summary
        categorical_cols = df.select_dtypes(include=['object', 'category']).columns
        for col in categorical_cols:
            stats['categorical_summary'][col] = {
                'unique_count': int(df[col].nunique()),
                'top_values': df[col].value_counts().head(10).to_dict()
            }
        
        logger.info(f"Summary statistics generated for {len(df.columns)} columns")
        
        return stats
    
    def correlation_analysis(self, df):
        """
        Perform correlation analysis on numeric columns.
        
        Args:
            df: Input DataFrame
        
        Returns:
            pd.DataFrame: Correlation matrix
        """
        if not self.analysis_config.get('correlation_analysis', True):
            logger.info("Correlation analysis disabled")
            return None
        
        logger.info("Performing correlation analysis...")
        
        numeric_df = df.select_dtypes(include=[np.number])
        
        if numeric_df.shape[1] < 2:
            logger.warning("Not enough numeric columns for correlation analysis")
            return None
        
        correlation_matrix = numeric_df.corr()
        
        logger.info(f"Correlation matrix computed for {correlation_matrix.shape[0]} numeric columns")
        
        return correlation_matrix
    
    def trend_detection(self, df, date_col=None, value_col=None):
        """
        Detect trends in time series data.
        
        Args:
            df: Input DataFrame
            date_col: Date column name
            value_col: Value column name to analyze trends
        
        Returns:
            dict: Trend analysis results
        """
        trend_config = self.analysis_config.get('trend_detection', {})
        
        if not trend_config.get('enabled', True):
            logger.info("Trend detection disabled")
            return {}
        
        if date_col is None:
            date_col = trend_config.get('date_column')
        if value_col is None:
            value_col = trend_config.get('value_column')
        
        if not date_col or not value_col:
            logger.warning("Date or value column not specified for trend detection")
            return {}
        
        if date_col not in df.columns or value_col not in df.columns:
            logger.warning(f"Columns not found: {date_col}, {value_col}")
            return {}
        
        logger.info(f"Detecting trends in '{value_col}' over time...")
        
        try:
            # Ensure date column is datetime
            if not pd.api.types.is_datetime64_any_dtype(df[date_col]):
                df_trend = df.copy()
                df_trend[date_col] = pd.to_datetime(df_trend[date_col], errors='coerce')
            else:
                df_trend = df.copy()
            
            # Drop rows with invalid dates
            df_trend = df_trend.dropna(subset=[date_col])
            
            if df_trend.empty:
                logger.warning("No valid dates found for trend analysis")
                return {}
            
            # Sort by date
            df_trend = df_trend.sort_values(date_col)
            
            # Group by date and aggregate
            if pd.api.types.is_numeric_dtype(df_trend[value_col]):
                daily_trend = df_trend.groupby(date_col)[value_col].agg(['mean', 'sum', 'count']).reset_index()
                
                # Calculate overall trend (simple linear regression slope)
                if len(daily_trend) > 1:
                    x = np.arange(len(daily_trend))
                    y = daily_trend['mean'].values
                    
                    # Remove NaN values
                    valid_mask = ~np.isnan(y)
                    if valid_mask.sum() > 1:
                        slope = np.polyfit(x[valid_mask], y[valid_mask], 1)[0]
                        
                        trend_direction = "increasing" if slope > 0 else "decreasing" if slope < 0 else "stable"
                        
                        trend_results = {
                            'date_column': date_col,
                            'value_column': value_col,
                            'trend_direction': trend_direction,
                            'slope': float(slope),
                            'data_points': len(daily_trend),
                            'date_range': {
                                'start': str(daily_trend[date_col].min()),
                                'end': str(daily_trend[date_col].max())
                            },
                            'daily_trend': daily_trend.to_dict('records')
                        }
                        
                        logger.info(f"Trend detected: {trend_direction} (slope: {slope:.4f})")
                        
                        return trend_results
            
            logger.info("Trend analysis completed")
            return {}
            
        except Exception as e:
            logger.error(f"Error in trend detection: {e}")
            return {}
    
    def distribution_analysis(self, df, columns=None):
        """
        Analyze distributions of numeric columns.
        
        Args:
            df: Input DataFrame
            columns: List of columns to analyze (default: all numeric)
        
        Returns:
            dict: Distribution analysis results
        """
        if not self.analysis_config.get('distribution_analysis', True):
            logger.info("Distribution analysis disabled")
            return {}
        
        if columns is None:
            columns = df.select_dtypes(include=[np.number]).columns.tolist()
        
        logger.info(f"Analyzing distributions for {len(columns)} columns...")
        
        distributions = {}
        
        for column in columns:
            if column not in df.columns:
                continue
            
            if not pd.api.types.is_numeric_dtype(df[column]):
                continue
            
            try:
                data = df[column].dropna()
                
                if len(data) == 0:
                    continue
                
                distributions[column] = {
                    'mean': float(data.mean()),
                    'median': float(data.median()),
                    'std': float(data.std()),
                    'skewness': float(data.skew()),
                    'kurtosis': float(data.kurtosis()),
                    'min': float(data.min()),
                    'max': float(data.max()),
                    'q25': float(data.quantile(0.25)),
                    'q50': float(data.quantile(0.50)),
                    'q75': float(data.quantile(0.75))
                }
            
            except Exception as e:
                logger.warning(f"Error analyzing distribution for '{column}': {e}")
        
        logger.info(f"Distribution analysis completed for {len(distributions)} columns")
        
        return distributions
    
    def generate_insights(self, df, stats=None, trends=None, distributions=None):
        """
        Generate key insights from analysis results.
        
        Args:
            df: Input DataFrame
            stats: Summary statistics
            trends: Trend analysis results
            distributions: Distribution analysis results
        
        Returns:
            list: List of insight strings
        """
        logger.info("Generating insights...")
        
        insights = []
        
        # Dataset overview
        insights.append(f"Dataset contains {df.shape[0]:,} rows and {df.shape[1]} columns")
        
        # Missing values insight
        missing_total = df.isnull().sum().sum()
        if missing_total > 0:
            missing_pct = (missing_total / (df.shape[0] * df.shape[1])) * 100
            insights.append(f"Missing values: {missing_total:,} ({missing_pct:.2f}% of total)")
        else:
            insights.append("No missing values detected")
        
        # Numeric columns insight
        numeric_cols = df.select_dtypes(include=[np.number]).columns
        if len(numeric_cols) > 0:
            insights.append(f"{len(numeric_cols)} numeric columns found")
        
        # Trend insights
        if trends and 'trend_direction' in trends:
            insights.append(f"Trend analysis: {trends['trend_direction'].capitalize()} trend detected in '{trends['value_column']}'")
        
        # Distribution insights
        if distributions:
            for col, dist in distributions.items():
                skewness = dist.get('skewness', 0)
                if abs(skewness) > 1:
                    direction = "right-skewed" if skewness > 0 else "left-skewed"
                    insights.append(f"'{col}' is {direction} (skewness: {skewness:.2f})")
        
        logger.info(f"Generated {len(insights)} insights")
        
        return insights
    
    def analyze_data(self, df):
        """
        Execute complete data analysis pipeline.
        
        Args:
            df: Input DataFrame
        
        Returns:
            dict: Complete analysis results
        """
        logger.info("Starting data analysis pipeline...")
        
        # Generate summary statistics
        stats = self.summary_statistics(df)
        
        # Perform correlation analysis
        correlation = self.correlation_analysis(df)
        
        # Detect trends
        trends = self.trend_detection(df)
        
        # Analyze distributions
        distributions = self.distribution_analysis(df)
        
        # Generate insights
        insights = self.generate_insights(df, stats, trends, distributions)
        
        analysis_results = {
            'statistics': stats,
            'correlation': correlation.to_dict() if correlation is not None else None,
            'trends': trends,
            'distributions': distributions,
            'insights': insights,
            'timestamp': datetime.now().isoformat()
        }
        
        logger.info("Data analysis completed")
        
        return analysis_results


class DataVisualizer:
    """
    Class responsible for creating and saving visualizations.
    """
    
    def __init__(self, config=None):
        """
        Initialize DataVisualizer with optional configuration.
        
        Args:
            config: Configuration dictionary (optional)
        """
        self.config = config or {}
        self.viz_config = self.config.get('visualization', {})
        
        # Set seaborn style
        sns.set_style("whitegrid")
        plt.rcParams['figure.figsize'] = (10, 6)
        plt.rcParams['font.size'] = 12
    
    def plot_distribution(self, df, column, save_path):
        """
        Plot distribution histogram for a column.
        
        Args:
            df: Input DataFrame
            column: Column to plot
            save_path: Path to save the plot
        """
        try:
            if column not in df.columns:
                logger.warning(f"Column '{column}' not found for distribution plot")
                return None
            
            if not pd.api.types.is_numeric_dtype(df[column]):
                logger.warning(f"Column '{column}' is not numeric")
                return None
            
            fig, ax = plt.subplots(figsize=(10, 6))
            
            df[column].dropna().hist(bins=30, ax=ax, edgecolor='black', alpha=0.7)
            ax.set_title(f'Distribution of {column}', fontsize=14, fontweight='bold')
            ax.set_xlabel(column, fontsize=12)
            ax.set_ylabel('Frequency', fontsize=12)
            
            plt.tight_layout()
            plt.savefig(save_path, dpi=150, bbox_inches='tight')
            plt.close()
            
            logger.info(f"Distribution plot saved: {save_path}")
            return save_path
        
        except Exception as e:
            logger.error(f"Error creating distribution plot for '{column}': {e}")
            return None
    
    def plot_correlation_heatmap(self, df, save_path):
        """
        Plot correlation heatmap.
        
        Args:
            df: Input DataFrame
            save_path: Path to save the plot
        """
        try:
            numeric_df = df.select_dtypes(include=[np.number])
            
            if numeric_df.shape[1] < 2:
                logger.warning("Not enough numeric columns for heatmap")
                return None
            
            corr_matrix = numeric_df.corr()
            
            fig, ax = plt.subplots(figsize=(12, 10))
            
            sns.heatmap(
                corr_matrix,
                annot=True,
                cmap='coolwarm',
                center=0,
                fmt='.2f',
                square=True,
                linewidths=0.5,
                ax=ax
            )
            
            ax.set_title('Correlation Heatmap', fontsize=14, fontweight='bold')
            
            plt.tight_layout()
            plt.savefig(save_path, dpi=150, bbox_inches='tight')
            plt.close()
            
            logger.info(f"Correlation heatmap saved: {save_path}")
            return save_path
        
        except Exception as e:
            logger.error(f"Error creating correlation heatmap: {e}")
            return None
    
    def plot_trend(self, df, date_col, value_col, save_path):
        """
        Plot time series trend.
        
        Args:
            df: Input DataFrame
            date_col: Date column
            value_col: Value column
            save_path: Path to save the plot
        """
        try:
            if date_col not in df.columns or value_col not in df.columns:
                logger.warning(f"Columns not found: {date_col}, {value_col}")
                return None
            
            df_plot = df.copy()
            
            if not pd.api.types.is_datetime64_any_dtype(df_plot[date_col]):
                df_plot[date_col] = pd.to_datetime(df_plot[date_col], errors='coerce')
            
            df_plot = df_plot.dropna(subset=[date_col])
            
            if df_plot.empty:
                logger.warning("No valid dates for trend plot")
                return None
            
            df_plot = df_plot.sort_values(date_col)
            
            # Group by date
            daily_data = df_plot.groupby(date_col)[value_col].mean().reset_index()
            
            fig, ax = plt.subplots(figsize=(12, 6))
            
            ax.plot(daily_data[date_col], daily_data[value_col], marker='o', linewidth=2, markersize=4)
            ax.set_title(f'Trend of {value_col} Over Time', fontsize=14, fontweight='bold')
            ax.set_xlabel('Date', fontsize=12)
            ax.set_ylabel(f'Average {value_col}', fontsize=12)
            
            plt.xticks(rotation=45)
            plt.tight_layout()
            plt.savefig(save_path, dpi=150, bbox_inches='tight')
            plt.close()
            
            logger.info(f"Trend plot saved: {save_path}")
            return save_path
        
        except Exception as e:
            logger.error(f"Error creating trend plot: {e}")
            return None
    
    def plot_bar_chart(self, df, x, y, save_path, agg_func='mean'):
        """
        Plot bar chart.
        
        Args:
            df: Input DataFrame
            x: X-axis column (categorical)
            y: Y-axis column (numeric)
            save_path: Path to save the plot
            agg_func: Aggregation function ('mean', 'sum', 'count')
        """
        try:
            if x not in df.columns or y not in df.columns:
                logger.warning(f"Columns not found: {x}, {y}")
                return None
            
            # Aggregate data
            if agg_func == 'mean':
                plot_data = df.groupby(x)[y].mean().reset_index()
            elif agg_func == 'sum':
                plot_data = df.groupby(x)[y].sum().reset_index()
            elif agg_func == 'count':
                plot_data = df.groupby(x)[y].count().reset_index()
            else:
                plot_data = df.groupby(x)[y].mean().reset_index()
            
            plot_data = plot_data.sort_values(y, ascending=False)
            
            fig, ax = plt.subplots(figsize=(12, 6))
            
            sns.barplot(data=plot_data, x=x, y=y, ax=ax, palette='viridis')
            ax.set_title(f'{agg_func.capitalize()} {y} by {x}', fontsize=14, fontweight='bold')
            ax.set_xlabel(x, fontsize=12)
            ax.set_ylabel(agg_func.capitalize() + ' ' + y, fontsize=12)
            
            plt.xticks(rotation=45)
            plt.tight_layout()
            plt.savefig(save_path, dpi=150, bbox_inches='tight')
            plt.close()
            
            logger.info(f"Bar chart saved: {save_path}")
            return save_path
        
        except Exception as e:
            logger.error(f"Error creating bar chart: {e}")
            return None
    
    def generate_all_visualizations(self, df, output_dir):
        """
        Generate all configured visualizations.
        
        Args:
            df: Input DataFrame
            output_dir: Directory to save visualizations
        
        Returns:
            list: List of saved visualization file paths
        """
        if not self.viz_config.get('enabled', True):
            logger.info("Visualization disabled")
            return []
        
        os.makedirs(output_dir, exist_ok=True)
        
        plots_config = self.viz_config.get('plots', [])
        saved_paths = []
        
        logger.info(f"Generating {len(plots_config)} visualizations...")
        
        for plot_config in plots_config:
            try:
                plot_type = plot_config.get('type')
                timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
                
                if plot_type == 'distribution':
                    column = plot_config.get('column')
                    if column:
                        save_path = os.path.join(output_dir, f'distribution_{column}_{timestamp}.png')
                        path = self.plot_distribution(df, column, save_path)
                        if path:
                            saved_paths.append(path)
                
                elif plot_type == 'heatmap':
                    save_path = os.path.join(output_dir, f'correlation_heatmap_{timestamp}.png')
                    path = self.plot_correlation_heatmap(df, save_path)
                    if path:
                        saved_paths.append(path)
                
                elif plot_type == 'trend':
                    date_col = plot_config.get('date_column')
                    value_col = plot_config.get('value_column')
                    if date_col and value_col:
                        save_path = os.path.join(output_dir, f'trend_{value_col}_{timestamp}.png')
                        path = self.plot_trend(df, date_col, value_col, save_path)
                        if path:
                            saved_paths.append(path)
                
                elif plot_type == 'bar_chart':
                    x = plot_config.get('x')
                    y = plot_config.get('y')
                    if x and y:
                        save_path = os.path.join(output_dir, f'bar_chart_{x}_{y}_{timestamp}.png')
                        path = self.plot_bar_chart(df, x, y, save_path)
                        if path:
                            saved_paths.append(path)
                
                else:
                    logger.warning(f"Unknown plot type: {plot_type}")
            
            except Exception as e:
                logger.error(f"Error generating visualization: {e}")
        
        logger.info(f"Generated {len(saved_paths)} visualizations")
        
        return saved_paths
