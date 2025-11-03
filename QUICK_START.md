# Quick Start Guide - Executing the Data Product Builder

## Prerequisites

1. **Install dependencies** (if not already done):
   ```bash
   python3 -m pip install -r requirements.txt
   ```

2. **Verify setup**:
   ```bash
   python3 verify_setup.py
   ```

## Your Datasets

You have the following datasets ready:
- `data/input/customers.csv`
- `data/input/orders.csv`
- `data/input/products.csv`

## Method 1: Command Line Interface (Recommended)

### Basic Usage

Run the system with a business requirement:

```bash
python3 main.py --requirement "Your business requirement here"
```

The system will automatically load all datasets from `data/input/` directory.

### Example 1: Customer Order Analysis

```bash
python3 main.py \
  --requirement "Create a data product that combines customer information with their order details to analyze customer purchase behavior. Include customer names, order dates, product names, and order amounts." \
  --product-name customer_order_analysis
```

### Example 2: Product Sales Summary

```bash
python3 main.py \
  --requirement "Build a comprehensive product sales data product that includes product details, order information, and customer information for sales reporting." \
  --product-name product_sales_summary
```

### Example 3: Specific Datasets Only

```bash
python3 main.py \
  --requirement "Combine customer and order data to create a purchase history report" \
  --datasets data/input/customers.csv data/input/orders.csv \
  --product-name purchase_history
```

## Method 2: Python API

Create a Python script to use the agents programmatically:

```python
from orchestrator import DataProductOrchestrator

# Initialize the orchestrator
orchestrator = DataProductOrchestrator()

# Define your business requirement
business_requirement = """
Create a data product that combines customer information with their order details 
to analyze customer purchase behavior. The data product should include customer 
names, order dates, product names, and order amounts for analysis purposes.
"""

# Build the data product
results = orchestrator.build_data_product(
    business_requirement=business_requirement,
    datasets=None,  # None means load all from data/input/
    product_name='my_data_product'
)

# Check the results
print("\n=== SUMMARY ===")
summary = results.get('summary', {})
print(f"Data Product File: {summary.get('data_product_file')}")
print(f"Test Status: {'PASSED' if summary.get('test_passed') else 'FAILED'}")
print(f"Verification Status: {'VERIFIED' if summary.get('verification_passed') else 'NOT VERIFIED'}")
```

Save this as `run_builder.py` and execute:
```bash
python3 run_builder.py
```

## Method 3: Run the Example Script

The example script demonstrates the complete workflow:

```bash
python3 example_usage.py
```

Note: This will create sample datasets if they don't exist, but since you already have datasets, it might overwrite yours. Better to use Method 1 or 2.

## Output

After execution, you'll find:

1. **Data Product File**: `data/output/[product_name].csv` (or your configured format)
2. **Log File**: `logs/data_product_builder.log`
3. **Console Output**: Detailed execution log with results from all agents

## Understanding the Process

The system follows these steps automatically:

1. **Analysis Agent**: Analyzes your requirement and identifies required attributes
2. **Developer Agent**: Creates the data product by selecting and joining data
3. **Testing Agent**: Tests data quality and integrity
4. **Verification Agent**: Verifies the product meets your business needs

## Tips for Best Results

1. **Be specific in requirements**: The more specific your business requirement, the better the attribute identification
   - ✅ Good: "Combine customer names, order dates, and product names from customer and order data"
   - ❌ Less clear: "Create a report"

2. **Check the log**: Review `logs/data_product_builder.log` for detailed information

3. **Review test results**: The summary shows test scores - aim for >80% for good quality

4. **Iterate if needed**: If attributes are missing, refine your requirement and re-run

## Troubleshooting

### "No datasets found"
- Make sure datasets are in `data/input/` directory
- Check file extensions are supported (.csv, .xlsx, .json, .parquet)

### "Missing attributes"
- Make your business requirement more specific
- Include attribute names in your requirement text

### Import errors
- Run: `python3 -m pip install -r requirements.txt`
- Verify: `python3 verify_setup.py`

## Next Steps

1. Try a simple requirement first to test the system
2. Review the output data product in `data/output/`
3. Check test and verification scores
4. Refine requirements as needed for better results


