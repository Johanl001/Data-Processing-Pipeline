"""
Sample Data Generator for the Data Processing Pipeline.
Generates realistic mock sales data with intentional missing values and duplicates for testing.
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import os


def generate_sample_data(output_path='data/raw/sample_data.csv', num_rows=1000):
    """
    Generate realistic sample sales data with missing values and duplicates.
    
    Args:
        output_path: Path to save the generated CSV file
        num_rows: Number of rows to generate
    """
    print(f"Generating sample data with {num_rows} rows...")
    
    np.random.seed(42)  # For reproducibility
    
    # Generate dates (last 2 years)
    start_date = datetime(2022, 1, 1)
    dates = [start_date + timedelta(days=int(x)) for x in np.random.randint(0, 730, num_rows)]
    
    # Product categories and names
    categories = ['Electronics', 'Clothing', 'Food & Beverages', 'Home & Garden', 'Sports']
    products = {
        'Electronics': ['Laptop', 'Smartphone', 'Tablet', 'Headphones', 'Smart Watch'],
        'Clothing': ['T-Shirt', 'Jeans', 'Jacket', 'Sneakers', 'Dress'],
        'Food & Beverages': ['Coffee', 'Tea', 'Snacks', 'Juice', 'Chocolate'],
        'Home & Garden': ['Plant Pot', 'Garden Tools', 'Bed Sheets', 'Curtains', 'Lamp'],
        'Sports': ['Yoga Mat', 'Dumbbells', 'Running Shoes', 'Tennis Racket', 'Basketball']
    }
    
    # Generate data
    data = {
        'Date': dates,
        'Product_Category': np.random.choice(categories, num_rows),
        'Product_Name': [],
        'Quantity': np.random.randint(1, 50, num_rows),
        'Unit_Price': np.round(np.random.uniform(10.0, 500.0, num_rows), 2),
        'Customer_ID': np.random.choice([f'CUST_{i:04d}' for i in range(1, 201)], num_rows),
        'Region': np.random.choice(['North', 'South', 'East', 'West', 'Central'], num_rows),
        'Payment_Method': np.random.choice(['Credit Card', 'Debit Card', 'PayPal', 'Cash', 'Bank Transfer'], num_rows),
        'Customer_Rating': np.round(np.random.uniform(1.0, 5.0, num_rows), 1)
    }
    
    # Assign product names based on category
    for i in range(num_rows):
        category = data['Product_Category'][i]
        data['Product_Name'].append(np.random.choice(products[category]))
    
    # Create DataFrame
    df = pd.DataFrame(data)
    
    # Calculate Revenue
    df['Revenue'] = df['Quantity'] * df['Unit_Price']
    
    # Introduce missing values (about 5% of data)
    missing_cols = ['Quantity', 'Unit_Price', 'Customer_Rating', 'Region', 'Payment_Method']
    for col in missing_cols:
        missing_mask = np.random.random(num_rows) < 0.05
        df.loc[missing_mask, col] = np.nan
    
    # Introduce some duplicates (about 2%)
    num_duplicates = int(num_rows * 0.02)
    duplicate_indices = np.random.choice(num_rows, num_duplicates, replace=False)
    duplicate_rows = df.iloc[duplicate_indices].copy()
    df = pd.concat([df, duplicate_rows], ignore_index=True)
    
    # Shuffle the data
    df = df.sample(frac=1, random_state=42).reset_index(drop=True)
    
    # Save to CSV
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    df.to_csv(output_path, index=False)
    
    print(f"✓ Sample data generated: {output_path}")
    print(f"  - Total rows: {len(df)}")
    print(f"  - Total columns: {len(df.columns)}")
    print(f"  - Missing values: {df.isnull().sum().sum()}")
    print(f"  - Duplicate rows: {df.duplicated().sum()}")
    print(f"\nSample data preview:")
    print(df.head(10))
    print(f"\nData types:")
    print(df.dtypes)
    print(f"\nBasic statistics:")
    print(df.describe())
    
    return df


if __name__ == '__main__':
    # Generate sample data
    generate_sample_data()
