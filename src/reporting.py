"""
Reporting Module for the Data Processing Pipeline.
Generates automated HTML reports with analysis results and visualizations.
"""

import os
import logging
from datetime import datetime
from jinja2 import Template

logger = logging.getLogger("DataPipeline")


class ReportGenerator:
    """
    Class responsible for generating automated reports from analysis results.
    """
    
    def __init__(self, config=None):
        """
        Initialize ReportGenerator with optional configuration.
        
        Args:
            config: Configuration dictionary (optional)
        """
        self.config = config or {}
        self.reporting_config = self.config.get('reporting', {})
    
    def create_summary(self, analysis_results):
        """
        Create a text summary from analysis results.
        
        Args:
            analysis_results: Dictionary containing analysis results
        
        Returns:
            str: Text summary
        """
        insights = analysis_results.get('insights', [])
        statistics = analysis_results.get('statistics', {})
        trends = analysis_results.get('trends', {})
        
        summary_lines = []
        summary_lines.append("=" * 80)
        summary_lines.append("DATA PROCESSING PIPELINE - ANALYSIS SUMMARY")
        summary_lines.append("=" * 80)
        summary_lines.append("")
        
        # Dataset overview
        shape = statistics.get('shape', (0, 0))
        summary_lines.append(f"Dataset: {shape[0]:,} rows × {shape[1]} columns")
        summary_lines.append(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        summary_lines.append("")
        
        # Key insights
        summary_lines.append("KEY INSIGHTS:")
        summary_lines.append("-" * 80)
        for insight in insights:
            summary_lines.append(f"  • {insight}")
        summary_lines.append("")
        
        # Trend analysis
        if trends:
            summary_lines.append("TREND ANALYSIS:")
            summary_lines.append("-" * 80)
            trend_direction = trends.get('trend_direction', 'N/A')
            value_column = trends.get('value_column', 'N/A')
            slope = trends.get('slope', 0)
            summary_lines.append(f"  • {value_column}: {trend_direction} trend (slope: {slope:.4f})")
            summary_lines.append("")
        
        # Missing values
        missing_values = statistics.get('missing_values', {})
        total_missing = sum(missing_values.values())
        if total_missing > 0:
            summary_lines.append("MISSING VALUES:")
            summary_lines.append("-" * 80)
            for col, count in missing_values.items():
                if count > 0:
                    summary_lines.append(f"  • {col}: {count:,} missing values")
            summary_lines.append("")
        
        summary_lines.append("=" * 80)
        
        return "\n".join(summary_lines)
    
    def generate_html_report(self, analysis_results, visualizations=None, output_path=None):
        """
        Generate an HTML report with analysis results and visualizations.
        
        Args:
            analysis_results: Dictionary containing analysis results
            visualizations: List of visualization file paths
            output_path: Path to save the HTML report
        
        Returns:
            str: Path to saved HTML report
        """
        if not self.reporting_config.get('enabled', True):
            logger.info("Report generation disabled")
            return None
        
        logger.info("Generating HTML report...")
        
        statistics = analysis_results.get('statistics', {})
        insights = analysis_results.get('insights', [])
        trends = analysis_results.get('trends', {})
        distributions = analysis_results.get('distributions', {})
        correlation = analysis_results.get('correlation')
        timestamp = analysis_results.get('timestamp', datetime.now().isoformat())
        
        # HTML template
        html_template = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Data Processing Pipeline - Analysis Report</title>
    <style>
        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            line-height: 1.6;
            color: #333;
            max-width: 1200px;
            margin: 0 auto;
            padding: 20px;
            background-color: #f5f5f5;
        }
        .container {
            background-color: white;
            padding: 40px;
            border-radius: 8px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        }
        h1 {
            color: #2c3e50;
            border-bottom: 3px solid #3498db;
            padding-bottom: 10px;
        }
        h2 {
            color: #34495e;
            border-bottom: 2px solid #ecf0f1;
            padding-bottom: 8px;
            margin-top: 30px;
        }
        h3 {
            color: #7f8c8d;
            margin-top: 20px;
        }
        .metadata {
            background-color: #ecf0f1;
            padding: 15px;
            border-radius: 5px;
            margin: 20px 0;
        }
        .insight {
            background-color: #e8f4f8;
            padding: 10px 15px;
            margin: 10px 0;
            border-left: 4px solid #3498db;
            border-radius: 3px;
        }
        .visualization {
            text-align: center;
            margin: 30px 0;
        }
        .visualization img {
            max-width: 100%;
            height: auto;
            border: 1px solid #ddd;
            border-radius: 5px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        }
        table {
            width: 100%;
            border-collapse: collapse;
            margin: 20px 0;
        }
        th, td {
            padding: 12px;
            text-align: left;
            border-bottom: 1px solid #ddd;
        }
        th {
            background-color: #3498db;
            color: white;
        }
        tr:hover {
            background-color: #f5f5f5;
        }
        .stats-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
            gap: 15px;
            margin: 20px 0;
        }
        .stat-card {
            background-color: #f8f9fa;
            padding: 15px;
            border-radius: 5px;
            border-left: 4px solid #3498db;
        }
        .stat-card h4 {
            margin: 0 0 10px 0;
            color: #2c3e50;
        }
        .trend-box {
            background-color: #fff3cd;
            padding: 15px;
            border-radius: 5px;
            border-left: 4px solid #ffc107;
            margin: 15px 0;
        }
    </style>
</head>
<body>
    <div class="container">
        <h1>📊 Data Processing Pipeline - Analysis Report</h1>
        
        <div class="metadata">
            <p><strong>Generated:</strong> {{ timestamp }}</p>
            <p><strong>Dataset Shape:</strong> {{ rows }} rows × {{ cols }} columns</p>
        </div>
        
        <h2>🔑 Key Insights</h2>
        {% for insight in insights %}
        <div class="insight">
            {{ insight }}
        </div>
        {% endfor %}
        
        {% if trends %}
        <h2>📈 Trend Analysis</h2>
        <div class="trend-box">
            <p><strong>Column:</strong> {{ trends.value_column }}</p>
            <p><strong>Trend Direction:</strong> {{ trends.trend_direction }}</p>
            <p><strong>Slope:</strong> {{ "%.4f"|format(trends.slope) }}</p>
            <p><strong>Data Points:</strong> {{ trends.data_points }}</p>
            {% if trends.date_range %}
            <p><strong>Date Range:</strong> {{ trends.date_range.start }} to {{ trends.date_range.end }}</p>
            {% endif %}
        </div>
        {% endif %}
        
        <h2>📋 Dataset Overview</h2>
        <div class="stats-grid">
            <div class="stat-card">
                <h4>Total Rows</h4>
                <p style="font-size: 24px; font-weight: bold; color: #2c3e50;">{{ "{:,}".format(rows) }}</p>
            </div>
            <div class="stat-card">
                <h4>Total Columns</h4>
                <p style="font-size: 24px; font-weight: bold; color: #2c3e50;">{{ cols }}</p>
            </div>
            <div class="stat-card">
                <h4>Numeric Columns</h4>
                <p style="font-size: 24px; font-weight: bold; color: #2c3e50;">{{ numeric_cols }}</p>
            </div>
            <div class="stat-card">
                <h4>Categorical Columns</h4>
                <p style="font-size: 24px; font-weight: bold; color: #2c3e50;">{{ categorical_cols }}</p>
            </div>
        </div>
        
        {% if missing_values and missing_values.values() | sum > 0 %}
        <h2>⚠️ Missing Values</h2>
        <table>
            <tr>
                <th>Column</th>
                <th>Missing Count</th>
            </tr>
            {% for col, count in missing_values.items() %}
            {% if count > 0 %}
            <tr>
                <td>{{ col }}</td>
                <td>{{ "{:,}".format(count) }}</td>
            </tr>
            {% endif %}
            {% endfor %}
        </table>
        {% endif %}
        
        {% if distributions %}
        <h2>📊 Distribution Analysis</h2>
        <table>
            <tr>
                <th>Column</th>
                <th>Mean</th>
                <th>Median</th>
                <th>Std Dev</th>
                <th>Min</th>
                <th>Max</th>
                <th>Skewness</th>
            </tr>
            {% for col, dist in distributions.items() %}
            <tr>
                <td>{{ col }}</td>
                <td>{{ "%.2f"|format(dist.mean) }}</td>
                <td>{{ "%.2f"|format(dist.median) }}</td>
                <td>{{ "%.2f"|format(dist.std) }}</td>
                <td>{{ "%.2f"|format(dist.min) }}</td>
                <td>{{ "%.2f"|format(dist.max) }}</td>
                <td>{{ "%.2f"|format(dist.skewness) }}</td>
            </tr>
            {% endfor %}
        </table>
        {% endif %}
        
        {% if visualizations %}
        <h2>📸 Visualizations</h2>
        {% for viz_path in visualizations %}
        <div class="visualization">
            <img src="{{ viz_path }}" alt="Visualization">
        </div>
        {% endfor %}
        {% endif %}
        
        <hr style="margin: 40px 0; border: none; border-top: 2px solid #ecf0f1;">
        <p style="text-align: center; color: #7f8c8d; font-size: 12px;">
            Report generated by Data Processing Pipeline | {{ timestamp }}
        </p>
    </div>
</body>
</html>
        """
        
        # Prepare template data
        shape = statistics.get('shape', (0, 0))
        rows, cols = shape
        
        # Count numeric and categorical columns
        dtypes = statistics.get('dtypes', {})
        numeric_cols = sum(1 for dtype in dtypes.values() if 'int' in str(dtype) or 'float' in str(dtype))
        categorical_cols = cols - numeric_cols
        
        # Prepare visualizations (convert to relative paths for HTML)
        viz_paths = []
        if visualizations:
            for viz_path in visualizations:
                # Use relative path for HTML
                if os.path.isabs(viz_path):
                    viz_paths.append(os.path.basename(viz_path))
                else:
                    viz_paths.append(viz_path)
        
        template_data = {
            'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'rows': rows,
            'cols': cols,
            'numeric_cols': numeric_cols,
            'categorical_cols': categorical_cols,
            'insights': insights,
            'trends': trends if trends else None,
            'missing_values': statistics.get('missing_values', {}),
            'distributions': distributions,
            'visualizations': viz_paths
        }
        
        try:
            # Render template
            template = Template(html_template)
            html_content = template.render(**template_data)
            
            # Set default output path if not provided
            if output_path is None:
                reports_dir = self.config.get('paths', {}).get('reports_dir', 'output/reports')
                os.makedirs(reports_dir, exist_ok=True)
                timestamp_str = datetime.now().strftime('%Y%m%d_%H%M%S')
                output_path = os.path.join(reports_dir, f'analysis_report_{timestamp_str}.html')
            
            # Ensure output directory exists
            os.makedirs(os.path.dirname(output_path), exist_ok=True)
            
            # Write HTML file
            with open(output_path, 'w', encoding='utf-8') as f:
                f.write(html_content)
            
            logger.info(f"HTML report saved: {output_path}")
            
            return output_path
        
        except Exception as e:
            logger.error(f"Error generating HTML report: {e}")
            raise
    
    def generate_report(self, analysis_results, visualizations=None, output_path=None):
        """
        Main method to generate report (HTML format).
        
        Args:
            analysis_results: Dictionary containing analysis results
            visualizations: List of visualization file paths
            output_path: Path to save the report
        
        Returns:
            str: Path to saved report
        """
        report_format = self.reporting_config.get('format', 'html')
        
        if report_format == 'html':
            return self.generate_html_report(analysis_results, visualizations, output_path)
        else:
            logger.warning(f"Report format '{report_format}' not supported, defaulting to HTML")
            return self.generate_html_report(analysis_results, visualizations, output_path)
