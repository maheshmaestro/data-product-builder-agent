# Simple Usage - Auto-Load Datasets

## Yes! You Can Run Without Specifying Datasets

The system **automatically loads all datasets** from the `data/input/` folder when you don't specify `--datasets`.

## Simplest Command

Just provide your business requirement:

```bash
python3 main.py --requirement "Your business requirement here"
```

**That's all!** The system will:
1. ✅ Automatically load ALL files from `data/input/`
2. ✅ Analyze your requirement
3. ✅ Pick the right attributes from any dataset
4. ✅ Create the data product

## Examples

### Example 1: All Datasets Automatically
```bash
python3 main.py \
  --requirement "Combine customer and sales transaction data to analyze customer purchases"
```

### Example 2: With Custom Product Name
```bash
python3 main.py \
  --requirement "Create a data product combining customer data, sales transactions, and forecast information" \
  --product-name my_analysis
```

### Example 3: Your Exact Command (Works Without --datasets!)
```bash
python3 main.py \
  --requirement "Combine customer and sales transaction data to analyze customer purchases"
```

**No need for `--datasets`!** It picks up Customer.csv, SalesTransaction.csv, and all other files automatically.

## When Would You Specify Datasets?

You only need `--datasets` if you want to:
- Use only specific datasets (ignore others)
- Use datasets from a different location
- Use datasets not in the input folder

## Summary

- **Without `--datasets`**: Loads ALL datasets from `data/input/` ✅ **RECOMMENDED**
- **With `--datasets`**: Uses only the specified datasets

Most of the time, you just need:
```bash
python3 main.py --requirement "Your requirement here"
```

That's it! 🎉


