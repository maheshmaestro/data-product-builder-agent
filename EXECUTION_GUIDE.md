# Execution Guide - Running Your Data Product Builder

## Your Available Datasets

You have the following datasets in `data/input/`:
- `Customer.csv` - Customer information
- `ExternalFactors.csv` - External factors data
- `Forecast.csv` - Forecast data
- `Inventory.csv` - Inventory information
- `Promotion.csv` - Promotion data
- `SalesTransaction.csv` - Sales transactions
- `Store.csv` - Store information
- `Product (1).csv` - Product data

## Quick Start - Three Ways to Execute

### Method 1: Simple Command Line (Easiest) - NO DATASETS NEEDED!

**Just provide your requirement - the system automatically loads ALL datasets from `data/input/` folder!**

```bash
python3 main.py --requirement "Create a data product that combines customer data, sales transactions, and forecast information for business analysis"
```

**That's it!** No need to specify `--datasets`. The system will:
- Automatically scan `data/input/` folder
- Load all supported files (CSV, Excel, JSON, Parquet)
- Analyze your requirement
- Pick the right attributes from any of the loaded datasets

### Method 2: Run Pre-built Example Script

I've created a ready-to-use script:

```bash
python3 run_example.py
```

This will run 3 examples and show you results.

### Method 3: Command Line with Specific Datasets

Specify which datasets to use:

```bash
python3 main.py \
  --requirement "Combine customer and sales transaction data to analyze customer purchases" \
  --datasets data/input/Customer.csv data/input/SalesTransaction.csv \
  --product-name customer_sales_analysis
```

## Example Use Cases for Your Datasets

### Example 1: Sales Analysis
```bash
python3 main.py \
  --requirement "Create a data product combining sales transactions, customer information, and store details to analyze sales performance by customer and store location" \
  --product-name sales_analysis
```

### Example 2: Inventory & Sales Correlation
```bash
python3 main.py \
  --requirement "Combine inventory data with sales transactions to understand inventory levels and sales patterns" \
  --product-name inventory_sales
```

### Example 3: Forecast Accuracy
```bash
python3 main.py \
  --requirement "Combine forecast data with actual sales transactions to analyze forecast accuracy" \
  --product-name forecast_accuracy
```

### Example 4: Customer Purchase Behavior
```bash
python3 main.py \
  --requirement "Create a comprehensive customer purchase behavior data product combining customer data, sales transactions, promotions, and store information" \
  --product-name customer_behavior
```

## Step-by-Step Execution

### Step 1: Verify Setup
```bash
python3 verify_setup.py
```

### Step 2: Install Dependencies (if not done)
```bash
python3 -m pip install -r requirements.txt
```

### Step 3: Run Your First Data Product

Choose one of these:

**Option A - All datasets:**
```bash
python3 main.py --requirement "Create a complete data product combining all available datasets for comprehensive business analysis"
```

**Option B - Specific datasets:**
```bash
python3 main.py \
  --requirement "Combine customer data with sales transactions" \
  --datasets data/input/Customer.csv data/input/SalesTransaction.csv
```

**Option C - Run example script:**
```bash
python3 run_example.py
```

### Step 4: Check Results

1. **Output file**: `data/output/[product_name].csv`
2. **Log file**: `logs/data_product_builder.log`
3. **Console output**: Shows test and verification results

## Understanding the Output

After execution, you'll see:

```
================================================================================
SUMMARY
================================================================================
Data Product: data/output/customer_sales_analysis.csv
Test Status: PASSED
Verification Status: VERIFIED
Test Score: 85.00%
Verification Score: 90.00%
================================================================================
```

- **Test Status**: Data quality checks (completeness, quality, consistency)
- **Verification Status**: Whether product meets your business requirement
- **Scores**: Higher is better (aim for >80%)

## What Happens Behind the Scenes

1. **Analysis Agent**: Reads your requirement, identifies which attributes from your datasets are needed
2. **Developer Agent**: Selects and joins data from multiple datasets
3. **Testing Agent**: Validates data quality and completeness
4. **Verification Agent**: Confirms the product serves your business need

## Tips for Better Results

1. **Be Specific**: Mention actual attribute names you want
   - ✅ "Include customer ID, customer name, transaction date, and sales amount"
   - ❌ "Create a report"

2. **Mention Datasets**: Reference which datasets to use
   - ✅ "Combine Customer.csv and SalesTransaction.csv"
   - ✅ "Use customer data with sales transactions"

3. **Define Purpose**: State what you'll use it for
   - ✅ "for sales analysis"
   - ✅ "to analyze customer behavior"

## Custom Business Requirements

You can create data products for any business need. Examples:

- **Marketing Analysis**: "Combine customer data, promotions, and sales to analyze promotion effectiveness"
- **Inventory Management**: "Merge inventory data with sales transactions to identify stock requirements"
- **Store Performance**: "Combine store data with sales transactions to analyze store performance"
- **Customer Segmentation**: "Use customer data with sales transactions to identify customer segments"

## Need Help?

- Check `logs/data_product_builder.log` for detailed execution logs
- Run `python3 verify_setup.py` to check if everything is set up correctly
- Review `QUICK_START.md` for more examples

## Next Steps

1. Run your first data product: `python3 run_example.py`
2. Check the output in `data/output/` directory
3. Review the results and refine your requirement if needed
4. Create more data products for different business needs!

