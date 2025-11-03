# Data Product Builder - Multi-Agent System

A sophisticated multi-agent system for building data products from multiple datasets. The system uses specialized agents to analyze business requirements, identify required attributes, create data products, test quality, and verify compliance with business needs.

## Architecture

The system consists of the following agents:

1. **Analysis Agent**: Analyzes business requirements and identifies required attributes from available datasets
2. **Developer Agent**: Creates the data product by selecting and joining data from multiple datasets
3. **Testing Agent**: Tests data quality, completeness, and integrity of the data product
4. **Verification Agent**: Verifies that the data product meets the original business requirements

## Features

- **Multi-dataset Support**: Load and combine data from multiple datasets (CSV, Excel, JSON, Parquet)
- **Intelligent Attribute Identification**: Automatically identifies required attributes based on business requirements
- **Automatic Joining**: Intelligently joins datasets based on common keys
- **Quality Testing**: Comprehensive testing of data quality, completeness, and consistency
- **Requirement Verification**: Verifies that the final data product meets business needs
- **Configurable**: Highly configurable through YAML configuration files

## Installation

**Requirements:** Python 3.9 or higher

1. Install required dependencies:
```bash
pip3 install -r requirements.txt
```

2. Create necessary directories:
```bash
mkdir -p data/input data/output logs
```

## Configuration

Edit `config.yaml` to customize agent behavior:

```yaml
agents:
  analysis:
    enabled: true
    model_type: "rule_based"
    
  developer:
    enabled: true
    output_format: "csv"  # csv, parquet, json
    
  testing:
    enabled: true
    test_coverage: 0.8
    
  verification:
    enabled: true
    strict_mode: false

data:
  input_path: "./data/input"
  output_path: "./data/output"
  supported_formats: ["csv", "xlsx", "json", "parquet"]
```

## Usage

### Command Line Interface

```bash
python3 main.py --requirement "Your business requirement here" --datasets dataset1.csv dataset2.csv --product-name my_product
```

**Arguments:**
- `--requirement, -r`: Business requirement description (required)
- `--datasets, -d`: Paths to dataset files (optional)
- `--config, -c`: Path to configuration file (default: ./config.yaml)
- `--product-name, -p`: Name for the output data product (optional)

### Python API

```python
from orchestrator import DataProductOrchestrator

# Initialize orchestrator
orchestrator = DataProductOrchestrator()

# Build data product
results = orchestrator.build_data_product(
    business_requirement="Create a data product that combines customer and order data...",
    datasets=['data/input/customers.csv', 'data/input/orders.csv'],
    product_name='customer_orders'
)

# Check results
print(results['summary'])
```

### Example Usage

Run the example script to see the system in action:

```bash
python3 example_usage.py
```

This will:
1. Create sample datasets
2. Run two example data product building scenarios
3. Demonstrate the complete workflow

## Workflow

The system follows this workflow:

1. **Dataset Loading**: Loads datasets from the specified input directory or provided paths
2. **Analysis**: Analysis agent analyzes the business requirement and identifies required attributes
3. **Development**: Developer agent creates the data product by selecting and joining relevant data
4. **Testing**: Testing agent validates data quality, completeness, and consistency
5. **Verification**: Verification agent ensures the data product meets business requirements

## Output

The system generates:
- **Data Product File**: The final data product in the specified format (CSV, Parquet, JSON, or Excel)
- **Test Results**: Comprehensive test results including quality scores
- **Verification Results**: Verification results confirming business requirement compliance
- **Summary Report**: Overall summary of the data product building process

## Agent Details

### Analysis Agent
- Extracts key terms from business requirements
- Identifies required attributes from available datasets
- Maps attributes to source datasets
- Creates data product specification

### Developer Agent
- Selects required attributes from source datasets
- Identifies join keys for combining datasets
- Performs intelligent dataset joining
- Saves the data product in specified format

### Testing Agent
- Tests completeness (all required attributes present)
- Tests data quality (nulls, duplicates)
- Tests data types (appropriate types)
- Tests consistency (no anomalies)
- Calculates overall quality score

### Verification Agent
- Verifies required attributes are present
- Verifies data product serves business need
- Verifies data is actionable
- Verifies data integrity
- Calculates verification score

## Logging

All operations are logged to both console and log file (configurable in `config.yaml`).

## Supported Data Formats

- CSV (.csv)
- Excel (.xlsx, .xls)
- JSON (.json)
- Parquet (.parquet)

## License

This project is provided as-is for data product building purposes.

