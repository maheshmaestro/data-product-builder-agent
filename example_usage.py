#!/usr/bin/env python3
"""
Example usage of the Data Product Builder.
"""
from orchestrator import DataProductOrchestrator
import pandas as pd
from pathlib import Path


def create_sample_datasets():
    """Create sample datasets for demonstration."""
    # Create data directories
    Path('./data/input').mkdir(parents=True, exist_ok=True)
    Path('./data/output').mkdir(parents=True, exist_ok=True)
    
    # Sample Dataset 1: Customer Data
    customers_data = {
        'customer_id': [1, 2, 3, 4, 5],
        'customer_name': ['Alice', 'Bob', 'Charlie', 'Diana', 'Eve'],
        'email': ['alice@example.com', 'bob@example.com', 'charlie@example.com', 
                  'diana@example.com', 'eve@example.com'],
        'registration_date': ['2023-01-15', '2023-02-20', '2023-03-10', 
                            '2023-04-05', '2023-05-12'],
        'country': ['USA', 'UK', 'USA', 'Canada', 'UK']
    }
    df_customers = pd.DataFrame(customers_data)
    df_customers.to_csv('./data/input/customers.csv', index=False)
    print("Created sample dataset: customers.csv")
    
    # Sample Dataset 2: Order Data
    orders_data = {
        'order_id': [101, 102, 103, 104, 105, 106],
        'customer_id': [1, 2, 1, 3, 2, 4],
        'product_name': ['Laptop', 'Mouse', 'Keyboard', 'Monitor', 'Laptop', 'Headphones'],
        'order_date': ['2024-01-20', '2024-02-15', '2024-03-05', 
                       '2024-04-10', '2024-05-01', '2024-06-15'],
        'amount': [999.99, 29.99, 79.99, 299.99, 999.99, 149.99],
        'status': ['completed', 'completed', 'pending', 'completed', 'completed', 'pending']
    }
    df_orders = pd.DataFrame(orders_data)
    df_orders.to_csv('./data/input/orders.csv', index=False)
    print("Created sample dataset: orders.csv")
    
    # Sample Dataset 3: Product Catalog
    products_data = {
        'product_id': [1, 2, 3, 4, 5],
        'product_name': ['Laptop', 'Mouse', 'Keyboard', 'Monitor', 'Headphones'],
        'category': ['Electronics', 'Accessories', 'Accessories', 'Electronics', 'Accessories'],
        'price': [999.99, 29.99, 79.99, 299.99, 149.99],
        'stock_quantity': [50, 200, 150, 75, 100]
    }
    df_products = pd.DataFrame(products_data)
    df_products.to_csv('./data/input/products.csv', index=False)
    print("Created sample dataset: products.csv")


def example_1():
    """Example 1: Build customer order analysis data product."""
    print("\n" + "=" * 80)
    print("EXAMPLE 1: Customer Order Analysis")
    print("=" * 80)
    
    orchestrator = DataProductOrchestrator()
    
    business_requirement = """
    Create a data product that combines customer information with their order details 
    to analyze customer purchase behavior. The data product should include customer 
    names, order dates, product names, and order amounts for analysis purposes.
    """
    
    results = orchestrator.build_data_product(
        business_requirement=business_requirement,
        product_name='customer_order_analysis'
    )
    
    print("\nResults:", results.get('summary', {}))


def example_2():
    """Example 2: Build product sales summary."""
    print("\n" + "=" * 80)
    print("EXAMPLE 2: Product Sales Summary")
    print("=" * 80)
    
    orchestrator = DataProductOrchestrator()
    
    business_requirement = """
    Build a comprehensive product sales data product that includes product details, 
    order information, and customer information. This will be used for sales 
    reporting and product performance analysis.
    """
    
    results = orchestrator.build_data_product(
        business_requirement=business_requirement,
        product_name='product_sales_summary'
    )
    
    print("\nResults:", results.get('summary', {}))


if __name__ == '__main__':
    # Create sample datasets
    print("Creating sample datasets...")
    create_sample_datasets()
    
    # Run examples
    example_1()
    example_2()
    
    print("\n" + "=" * 80)
    print("Examples completed!")
    print("=" * 80)

