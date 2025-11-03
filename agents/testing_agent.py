"""
Testing Agent - Tests the quality and integrity of the data product.
"""
import pandas as pd
from typing import Dict, Any, List, Optional
from pathlib import Path
from .base_agent import BaseAgent


class TestingAgent(BaseAgent):
    """Agent that tests the data product quality."""
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        super().__init__("TestingAgent", config)
        self.test_coverage = config.get('test_coverage', 0.8) if config else 0.8
        
    def execute(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Test the data product quality.
        
        Context should contain:
        - data_product_file: Path to the data product file
        - data_product_spec: Specification from analysis agent
        
        Returns:
            Dictionary containing test results
        """
        self.update_status("testing")
        
        # Validate input
        required_keys = ['data_product_file']
        if not self.validate_input(context, required_keys):
            self.update_status("error")
            return {'error': 'Missing required keys in context'}
        
        data_product_file = context['data_product_file']
        spec = context.get('data_product_spec', {})
        
        self.log(f"Testing data product: {data_product_file}")
        
        try:
            # Load the data product
            df = self._load_data_product(data_product_file)
            
            # Run tests
            test_results = self._run_tests(df, spec)
            
            # Calculate overall score
            overall_score = self._calculate_score(test_results)
            
            self.results = {
                'test_results': test_results,
                'overall_score': overall_score,
                'passed': overall_score >= self.test_coverage,
                'record_count': len(df),
                'column_count': len(df.columns)
            }
            
            status_msg = "PASSED" if self.results['passed'] else "FAILED"
            self.log(f"Testing complete: {status_msg} (Score: {overall_score:.2%})")
            self.update_status("completed")
            
            return self.results
            
        except Exception as e:
            self.log(f"Error during testing: {str(e)}", "ERROR")
            self.update_status("error")
            return {'error': str(e)}
    
    def _load_data_product(self, file_path: str) -> pd.DataFrame:
        """Load the data product from file."""
        path = Path(file_path)
        
        if not path.exists():
            raise FileNotFoundError(f"Data product file not found: {file_path}")
        
        if path.suffix == '.csv':
            return pd.read_csv(file_path)
        elif path.suffix in ['.xlsx', '.xls']:
            return pd.read_excel(file_path)
        elif path.suffix == '.json':
            return pd.read_json(file_path)
        elif path.suffix == '.parquet':
            return pd.read_parquet(file_path)
        else:
            raise ValueError(f"Unsupported file format: {path.suffix}")
    
    def _run_tests(self, df: pd.DataFrame, spec: Dict[str, Any]) -> Dict[str, Dict[str, Any]]:
        """
        Run all tests on the data product.
        
        Args:
            df: DataFrame to test
            spec: Data product specification
            
        Returns:
            Dictionary of test results
        """
        test_results = {}
        
        # Test 1: Completeness - Check for required attributes
        test_results['completeness'] = self._test_completeness(df, spec)
        
        # Test 2: Data quality - Check for nulls, duplicates
        test_results['data_quality'] = self._test_data_quality(df)
        
        # Test 3: Data types - Verify data types are appropriate
        test_results['data_types'] = self._test_data_types(df)
        
        # Test 4: Record count - Check if we have reasonable number of records
        test_results['record_count'] = self._test_record_count(df)
        
        # Test 5: Consistency - Check for data consistency
        test_results['consistency'] = self._test_consistency(df)
        
        return test_results
    
    def _test_completeness(self, df: pd.DataFrame, spec: Dict[str, Any]) -> Dict[str, Any]:
        """Test if all required attributes are present."""
        required_attributes = spec.get('required_attributes', [])
        missing_attributes = [attr for attr in required_attributes if attr not in df.columns]
        
        score = 1.0 if not missing_attributes else max(0, 1 - (len(missing_attributes) / len(required_attributes)))
        
        return {
            'passed': len(missing_attributes) == 0,
            'score': score,
            'missing_attributes': missing_attributes,
            'present_attributes': len(required_attributes) - len(missing_attributes)
        }
    
    def _test_data_quality(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Test data quality metrics."""
        total_cells = len(df) * len(df.columns)
        null_count = df.isnull().sum().sum()
        null_percentage = null_count / total_cells if total_cells > 0 else 0
        
        duplicate_count = df.duplicated().sum()
        duplicate_percentage = duplicate_count / len(df) if len(df) > 0 else 0
        
        # Score based on low null and duplicate percentages
        score = max(0, 1 - null_percentage - duplicate_percentage)
        
        return {
            'passed': null_percentage < 0.1 and duplicate_percentage < 0.05,
            'score': score,
            'null_count': int(null_count),
            'null_percentage': null_percentage,
            'duplicate_count': int(duplicate_count),
            'duplicate_percentage': duplicate_percentage
        }
    
    def _test_data_types(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Test if data types are appropriate."""
        type_issues = []
        
        for col in df.columns:
            col_lower = col.lower()
            dtype = str(df[col].dtype)
            
            # Check for common type mismatches
            if 'id' in col_lower or 'code' in col_lower:
                # IDs should typically be strings or integers, not floats
                if 'float' in dtype and df[col].isnull().sum() == 0:
                    type_issues.append(f"{col}: ID should not be float")
            
            if 'date' in col_lower:
                # Date columns should be datetime
                if 'object' in dtype or 'int' in dtype:
                    type_issues.append(f"{col}: Date should be datetime type")
        
        score = max(0, 1 - (len(type_issues) / max(1, len(df.columns))))
        
        return {
            'passed': len(type_issues) == 0,
            'score': score,
            'type_issues': type_issues,
            'total_columns': len(df.columns)
        }
    
    def _test_record_count(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Test if record count is reasonable."""
        record_count = len(df)
        has_records = record_count > 0
        
        return {
            'passed': has_records,
            'score': 1.0 if has_records else 0.0,
            'record_count': record_count,
            'is_empty': not has_records
        }
    
    def _test_consistency(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Test data consistency."""
        consistency_issues = []
        
        # Check for columns with all null values
        for col in df.columns:
            if df[col].isnull().all():
                consistency_issues.append(f"{col}: All values are null")
        
        # Check for columns with only one unique value (might indicate data quality issue)
        for col in df.columns:
            if df[col].nunique() == 1 and len(df) > 1:
                consistency_issues.append(f"{col}: Only one unique value for {len(df)} records")
        
        score = max(0, 1 - (len(consistency_issues) / max(1, len(df.columns))))
        
        return {
            'passed': len(consistency_issues) == 0,
            'score': score,
            'consistency_issues': consistency_issues
        }
    
    def _calculate_score(self, test_results: Dict[str, Dict[str, Any]]) -> float:
        """Calculate overall test score."""
        if not test_results:
            return 0.0
        
        scores = [result.get('score', 0.0) for result in test_results.values()]
        return sum(scores) / len(scores) if scores else 0.0


