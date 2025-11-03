#!/usr/bin/env python3
"""
Example script to run the Data Product Builder with your datasets.
"""
from orchestrator import DataProductOrchestrator


def main():
    """Run the data product builder."""
    print("=" * 80)
    print("Data Product Builder - Example Execution")
    print("=" * 80)
    print()
    
    # Initialize the orchestrator
    orchestrator = DataProductOrchestrator()
    
    # Example 1: Combine Customer and Forecast data
    print("\n" + "=" * 80)
    print("EXAMPLE 1: Customer Forecast Analysis")
    print("=" * 80)
    
    business_requirement_1 = """
    Create a data product that combines customer information with forecast data.
    Include customer details, forecast dates, and forecast values to analyze 
    customer predictions and forecasting patterns.
    """
    
    results_1 = orchestrator.build_data_product(
        business_requirement=business_requirement_1,
        product_name='customer_forecast_analysis'
    )
    
    # Example 2: Customer with External Factors
    print("\n" + "=" * 80)
    print("EXAMPLE 2: Customer External Factors Analysis")
    print("=" * 80)
    
    business_requirement_2 = """
    Build a comprehensive data product combining customer data with external factors.
    Include customer information, external factor details, and dates to understand 
    how external factors relate to customer data.
    """
    
    results_2 = orchestrator.build_data_product(
        business_requirement=business_requirement_2,
        product_name='customer_external_factors'
    )
    
    # Example 3: All datasets combined
    print("\n" + "=" * 80)
    print("EXAMPLE 3: Complete Analysis (All Datasets)")
    print("=" * 80)
    
    business_requirement_3 = """
    Create a complete data product that combines customer data, forecast information, 
    and external factors. Include all relevant attributes to provide a comprehensive 
    view for business analysis and reporting.
    """
    
    results_3 = orchestrator.build_data_product(
        business_requirement=business_requirement_3,
        product_name='complete_analysis'
    )
    
    # Print summaries
    print("\n" + "=" * 80)
    print("SUMMARY OF ALL EXECUTIONS")
    print("=" * 80)
    
    for i, results in enumerate([results_1, results_2, results_3], 1):
        if 'error' not in results:
            summary = results.get('summary', {})
            print(f"\nExample {i}:")
            print(f"  Data Product: {summary.get('data_product_file', 'N/A')}")
            print(f"  Test Status: {'PASSED ✅' if summary.get('test_passed') else 'FAILED ❌'}")
            print(f"  Verification: {'VERIFIED ✅' if summary.get('verification_passed') else 'NOT VERIFIED ❌'}")
        else:
            print(f"\nExample {i}: ERROR - {results.get('error')}")
    
    print("\n" + "=" * 80)
    print("Execution Complete! Check data/output/ for your data products.")
    print("=" * 80)


if __name__ == '__main__':
    main()


