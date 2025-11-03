#!/usr/bin/env python3
"""
Main entry point for the Data Product Builder.
"""
import argparse
import sys
from pathlib import Path
from orchestrator import DataProductOrchestrator


def main():
    """Main function to run the data product builder."""
    parser = argparse.ArgumentParser(
        description='Build data products from multiple datasets using multi-agent system'
    )
    
    parser.add_argument(
        '--requirement',
        '-r',
        type=str,
        required=True,
        help='Business requirement description'
    )
    
    parser.add_argument(
        '--datasets',
        '-d',
        type=str,
        nargs='+',
        help='Paths to dataset files (optional, will load all from input directory if not provided)'
    )
    
    parser.add_argument(
        '--config',
        '-c',
        type=str,
        default='./config.yaml',
        help='Path to configuration file (default: ./config.yaml)'
    )
    
    parser.add_argument(
        '--product-name',
        '-p',
        type=str,
        help='Name for the output data product (default: data_product)'
    )
    
    args = parser.parse_args()
    
    # Initialize orchestrator
    orchestrator = DataProductOrchestrator(config_path=args.config)
    
    # Build data product
    results = orchestrator.build_data_product(
        business_requirement=args.requirement,
        datasets=args.datasets,
        product_name=args.product_name
    )
    
    # Print summary
    if 'error' in results:
        print(f"\nERROR: {results['error']}", file=sys.stderr)
        sys.exit(1)
    
    summary = results.get('summary', {})
    print("\n" + "=" * 80)
    print("SUMMARY")
    print("=" * 80)
    print(f"Data Product: {summary.get('data_product_file', 'N/A')}")
    print(f"Test Status: {'PASSED' if summary.get('test_passed') else 'FAILED'}")
    print(f"Verification Status: {'VERIFIED' if summary.get('verification_passed') else 'NOT VERIFIED'}")
    print(f"Test Score: {summary.get('test_score', 0):.2%}")
    print(f"Verification Score: {summary.get('verification_score', 0):.2%}")
    print("=" * 80)
    
    # Exit with appropriate code
    if summary.get('test_passed') and summary.get('verification_passed'):
        sys.exit(0)
    else:
        sys.exit(1)


if __name__ == '__main__':
    main()

