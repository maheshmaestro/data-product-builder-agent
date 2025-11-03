"""
Verification Agent - Verifies the data product meets business requirements.
"""
import pandas as pd
from typing import Dict, Any, List, Optional
from pathlib import Path
from .base_agent import BaseAgent


class VerificationAgent(BaseAgent):
    """Agent that verifies the data product meets business requirements."""
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        super().__init__("VerificationAgent", config)
        self.strict_mode = config.get('strict_mode', False) if config else False
        
    def execute(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Verify the data product meets business requirements.
        
        Context should contain:
        - data_product_file: Path to the data product file
        - data_product_spec: Specification from analysis agent
        - business_requirement: Original business requirement
        
        Returns:
            Dictionary containing verification results
        """
        self.update_status("verifying")
        
        # Validate input
        required_keys = ['data_product_file', 'data_product_spec', 'business_requirement']
        if not self.validate_input(context, required_keys):
            self.update_status("error")
            return {'error': 'Missing required keys in context'}
        
        data_product_file = context['data_product_file']
        spec = context['data_product_spec']
        business_requirement = context['business_requirement']
        
        self.log(f"Verifying data product against business requirements...")
        
        try:
            # Load the data product
            df = self._load_data_product(data_product_file)
            
            # Verify against requirements
            verification_results = self._verify_requirements(df, spec, business_requirement)
            
            # Calculate verification score
            verification_score = self._calculate_verification_score(verification_results)
            
            # Determine if verification passed
            passed = verification_score >= 0.8 if not self.strict_mode else verification_score >= 0.95
            
            self.results = {
                'verification_results': verification_results,
                'verification_score': verification_score,
                'passed': passed,
                'business_requirement': business_requirement,
                'compliance_summary': self._generate_compliance_summary(verification_results)
            }
            
            status_msg = "VERIFIED" if passed else "NOT VERIFIED"
            self.log(f"Verification complete: {status_msg} (Score: {verification_score:.2%})")
            self.update_status("completed")
            
            return self.results
            
        except Exception as e:
            self.log(f"Error during verification: {str(e)}", "ERROR")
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
    
    def _verify_requirements(
        self,
        df: pd.DataFrame,
        spec: Dict[str, Any],
        business_requirement: str
    ) -> Dict[str, Dict[str, Any]]:
        """
        Verify the data product against business requirements.
        
        Args:
            df: Data product DataFrame
            spec: Data product specification
            business_requirement: Business requirement text
            
        Returns:
            Dictionary of verification results
        """
        verification_results = {}
        
        # Verify 1: Required attributes are present
        verification_results['attributes_present'] = self._verify_attributes(df, spec)
        
        # Verify 2: Data product serves the business need
        verification_results['business_need'] = self._verify_business_need(df, business_requirement)
        
        # Verify 3: Data is actionable (has records)
        verification_results['actionability'] = self._verify_actionability(df)
        
        # Verify 4: Data integrity maintained
        verification_results['integrity'] = self._verify_integrity(df, spec)
        
        return verification_results
    
    def _verify_attributes(self, df: pd.DataFrame, spec: Dict[str, Any]) -> Dict[str, Any]:
        """Verify required attributes are present."""
        required_attributes = spec.get('required_attributes', [])
        present_attributes = [attr for attr in required_attributes if attr in df.columns]
        
        coverage = len(present_attributes) / len(required_attributes) if required_attributes else 1.0
        
        return {
            'passed': coverage >= 0.8,
            'coverage': coverage,
            'required_count': len(required_attributes),
            'present_count': len(present_attributes),
            'missing': [attr for attr in required_attributes if attr not in df.columns]
        }
    
    def _verify_business_need(self, df: pd.DataFrame, requirement: str) -> Dict[str, Any]:
        """Verify the data product serves the business need."""
        requirement_lower = requirement.lower()
        
        # Extract key business concepts from requirement
        key_concepts = []
        business_keywords = ['customer', 'product', 'sales', 'revenue', 'order', 'transaction']
        
        for keyword in business_keywords:
            if keyword in requirement_lower:
                key_concepts.append(keyword)
        
        # Check if data product has relevant columns
        df_columns_lower = [col.lower() for col in df.columns]
        matched_concepts = [concept for concept in key_concepts if any(
            concept in col for col in df_columns_lower
        )]
        
        relevance_score = len(matched_concepts) / len(key_concepts) if key_concepts else 0.5
        
        # Check if we have substantial data
        has_data = len(df) > 0
        
        # Overall score
        score = (relevance_score * 0.6) + (1.0 if has_data else 0.0) * 0.4
        
        return {
            'passed': score >= 0.7,
            'score': score,
            'key_concepts': key_concepts,
            'matched_concepts': matched_concepts,
            'has_data': has_data
        }
    
    def _verify_actionability(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Verify the data product is actionable."""
        has_records = len(df) > 0
        has_columns = len(df.columns) > 0
        
        # Check if key columns have non-null values
        if has_records and has_columns:
            non_null_columns = df.columns[df.notnull().any()].tolist()
            has_usable_data = len(non_null_columns) > 0
        else:
            has_usable_data = False
        
        return {
            'passed': has_records and has_columns and has_usable_data,
            'has_records': has_records,
            'has_columns': has_columns,
            'has_usable_data': has_usable_data,
            'record_count': len(df)
        }
    
    def _verify_integrity(self, df: pd.DataFrame, spec: Dict[str, Any]) -> Dict[str, Any]:
        """Verify data integrity."""
        integrity_issues = []
        
        # Check for duplicate records
        duplicate_count = df.duplicated().sum()
        if duplicate_count > 0:
            integrity_issues.append(f"Found {duplicate_count} duplicate records")
        
        # Check for excessive nulls in key columns
        join_keys = spec.get('join_keys', [])
        for key in join_keys:
            if key in df.columns:
                null_count = df[key].isnull().sum()
                null_percentage = null_count / len(df) if len(df) > 0 else 0
                if null_percentage > 0.1:
                    integrity_issues.append(f"Join key '{key}' has {null_percentage:.1%} null values")
        
        score = max(0, 1 - (len(integrity_issues) * 0.2))
        
        return {
            'passed': len(integrity_issues) == 0,
            'score': score,
            'issues': integrity_issues,
            'duplicate_count': int(duplicate_count)
        }
    
    def _calculate_verification_score(self, verification_results: Dict[str, Dict[str, Any]]) -> float:
        """Calculate overall verification score."""
        if not verification_results:
            return 0.0
        
        # Weight different verification aspects
        weights = {
            'attributes_present': 0.3,
            'business_need': 0.4,
            'actionability': 0.2,
            'integrity': 0.1
        }
        
        total_score = 0.0
        total_weight = 0.0
        
        for key, result in verification_results.items():
            weight = weights.get(key, 0.25)  # Default weight if not specified
            score = result.get('score', result.get('coverage', 1.0 if result.get('passed') else 0.0))
            total_score += score * weight
            total_weight += weight
        
        return total_score / total_weight if total_weight > 0 else 0.0
    
    def _generate_compliance_summary(self, verification_results: Dict[str, Dict[str, Any]]) -> Dict[str, Any]:
        """Generate a summary of compliance."""
        summary = {
            'total_checks': len(verification_results),
            'passed_checks': sum(1 for r in verification_results.values() if r.get('passed', False)),
            'failed_checks': sum(1 for r in verification_results.values() if not r.get('passed', False)),
            'details': {}
        }
        
        for key, result in verification_results.items():
            summary['details'][key] = {
                'passed': result.get('passed', False),
                'message': self._get_check_message(key, result)
            }
        
        return summary
    
    def _get_check_message(self, check_name: str, result: Dict[str, Any]) -> str:
        """Get a human-readable message for a check."""
        if check_name == 'attributes_present':
            return f"{result.get('present_count', 0)}/{result.get('required_count', 0)} required attributes present"
        elif check_name == 'business_need':
            return f"Relevance score: {result.get('score', 0):.1%}"
        elif check_name == 'actionability':
            return f"Actionable: {result.get('record_count', 0)} records available"
        elif check_name == 'integrity':
            issues = result.get('issues', [])
            return f"{'No issues' if not issues else len(issues) + ' issues found'}"
        else:
            return "Check completed"


