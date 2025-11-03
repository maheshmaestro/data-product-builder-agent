"""
Analysis Agent - Analyzes business requirements and identifies required attributes.
"""
from typing import Dict, Any, List, Optional
from .base_agent import BaseAgent
from .data_handler import DataHandler


class AnalysisAgent(BaseAgent):
    """Agent that analyzes business requirements and identifies required attributes."""
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        super().__init__("AnalysisAgent", config)
        self.data_handler = None
        
    def execute(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Analyze business requirements and identify required attributes.
        
        Context should contain:
        - business_requirement: Description of the business need
        - data_handler: DataHandler instance
        - datasets: Dictionary of available datasets
        
        Returns:
            Dictionary containing:
            - required_attributes: List of required attribute names
            - attribute_mapping: Mapping of attributes to source datasets
            - data_product_spec: Specification for the data product
        """
        self.update_status("analyzing")
        
        # Validate input
        required_keys = ['business_requirement']
        if not self.validate_input(context, required_keys):
            self.update_status("error")
            return {'error': 'Missing required keys in context'}
        
        business_requirement = context.get('business_requirement', '')
        self.data_handler = context.get('data_handler')
        
        if not self.data_handler:
            self.update_status("error")
            return {'error': 'DataHandler not provided in context'}
        
        # Analyze the requirement and identify attributes
        self.log(f"Analyzing business requirement: {business_requirement[:100]}...")
        
        # Get all available datasets and their metadata
        datasets_metadata = self.data_handler.get_all_metadata()
        
        # Extract key terms from business requirement
        requirement_terms = self._extract_terms(business_requirement)
        
        # Identify focused datasets for this requirement
        focused_datasets = self._identify_focused_datasets(business_requirement, datasets_metadata)
        
        # Identify required attributes
        required_attributes = self._identify_attributes(
            requirement_terms, 
            datasets_metadata,
            business_requirement,
            focused_datasets
        )
        
        # Map attributes to source datasets
        attribute_mapping = self._map_attributes_to_datasets(
            required_attributes,
            datasets_metadata
        )
        
        # Create data product specification
        data_product_spec = self._create_specification(
            required_attributes,
            attribute_mapping,
            business_requirement
        )
        
        self.results = {
            'required_attributes': required_attributes,
            'attribute_mapping': attribute_mapping,
            'data_product_spec': data_product_spec,
            'requirement_terms': requirement_terms
        }
        
        self.log(f"Analysis complete. Identified {len(required_attributes)} required attributes")
        self.update_status("completed")
        
        return self.results
    
    def _extract_terms(self, requirement: str) -> List[str]:
        """
        Extract key terms from business requirement.
        
        Args:
            requirement: Business requirement text
            
        Returns:
            List of extracted terms
        """
        # Common business terms that might indicate attributes
        business_keywords = [
            'customer', 'user', 'product', 'order', 'transaction', 'sales', 'revenue',
            'date', 'time', 'location', 'region', 'country', 'city', 'address',
            'id', 'name', 'email', 'phone', 'status', 'type', 'category',
            'price', 'cost', 'quantity', 'amount', 'total', 'count',
            'age', 'gender', 'demographic', 'segment'
        ]
        
        requirement_lower = requirement.lower()
        found_terms = [term for term in business_keywords if term in requirement_lower]
        
        # Also extract common patterns (capitalized words, quoted strings)
        import re
        capitalized_words = re.findall(r'\b[A-Z][a-z]+\b', requirement)
        found_terms.extend([w.lower() for w in capitalized_words])
        
        return list(set(found_terms))
    
    def _identify_focused_datasets(
        self,
        requirement: str,
        datasets_metadata: Dict[str, Dict[str, Any]]
    ) -> List[str]:
        """
        Identify focused datasets based on requirement keywords.
        
        Args:
            requirement: Business requirement text
            datasets_metadata: Metadata of all available datasets
            
        Returns:
            List of dataset names to focus on
        """
        requirement_lower = requirement.lower()
        focused = []
        
        # Map keywords to dataset names
        keyword_to_dataset = {
            'forecast': ['Forecast'],
            'externalfactors': ['ExternalFactors'],
            'external factors': ['ExternalFactors'],
            'weather': ['ExternalFactors'],
            'disruption': ['ExternalFactors'],
            'order': ['Forecast', 'orders'],
            'product': ['Product (1)', 'products'],
            'inventory': ['Inventory'],
            'customer': ['Customer', 'customers'],
            'sales': ['SalesTransaction'],
            'transaction': ['SalesTransaction'],
            'store': ['Store'],
            'promotion': ['Promotion']
        }
        
        for keyword, dataset_names in keyword_to_dataset.items():
            if keyword in requirement_lower:
                for ds_name in dataset_names:
                    if ds_name in datasets_metadata and ds_name not in focused:
                        focused.append(ds_name)
        
        return focused
    
    def _identify_attributes(
        self, 
        terms: List[str], 
        datasets_metadata: Dict[str, Dict[str, Any]],
        requirement: str,
        focused_datasets: Optional[List[str]] = None
    ) -> List[str]:
        """
        Identify required attributes based on terms and available data.
        
        Args:
            terms: Extracted terms from requirement
            datasets_metadata: Metadata of all available datasets
            requirement: Business requirement text
            
        Returns:
            List of required attribute names
        """
        required_attributes = []
        requirement_lower = requirement.lower()
        
        # If focused datasets are specified, prioritize them
        datasets_to_search = focused_datasets if focused_datasets else list(datasets_metadata.keys())
        
        # Search through datasets for matching columns (prioritize focused datasets)
        for dataset_name in datasets_to_search:
            if dataset_name not in datasets_metadata:
                continue
            metadata = datasets_metadata[dataset_name]
            for column_name in metadata.get('columns', []):
                column_lower = column_name.lower()
                
                # Check if column matches any term or appears in requirement
                matches_term = any(term in column_lower for term in terms)
                matches_requirement = column_lower in requirement_lower or any(
                    word in column_lower for word in requirement.split() if len(word) > 3
                )
                
                # Include common identifiers and important fields
                is_identifier = any(id_term in column_lower for id_term in ['id', 'key', 'code', 'number'])
                is_important = any(imp in column_lower for imp in ['name', 'date', 'amount', 'total', 'status'])
                
                if matches_term or matches_requirement or is_identifier or is_important:
                    if column_name not in required_attributes:
                        required_attributes.append(column_name)
        
        # If no attributes found, suggest columns from focused datasets or all
        if not required_attributes:
            self.log("No specific attributes identified, analyzing available columns", "WARNING")
            target_datasets = focused_datasets if focused_datasets else list(datasets_metadata.keys())
            for dataset_name in target_datasets:
                if dataset_name in datasets_metadata:
                    metadata = datasets_metadata[dataset_name]
                    required_attributes.extend(metadata.get('columns', []))
        
        return list(set(required_attributes))
    
    def _map_attributes_to_datasets(
        self,
        attributes: List[str],
        datasets_metadata: Dict[str, Dict[str, Any]]
    ) -> Dict[str, List[str]]:
        """
        Map attributes to their source datasets.
        
        Args:
            attributes: List of attribute names
            datasets_metadata: Metadata of all available datasets
            
        Returns:
            Dictionary mapping attribute names to list of dataset names
        """
        mapping = {}
        
        for attr in attributes:
            datasets_with_attr = []
            for dataset_name, metadata in datasets_metadata.items():
                if attr in metadata.get('columns', []):
                    datasets_with_attr.append(dataset_name)
            mapping[attr] = datasets_with_attr
        
        return mapping
    
    def _create_specification(
        self,
        attributes: List[str],
        attribute_mapping: Dict[str, List[str]],
        requirement: str
    ) -> Dict[str, Any]:
        """
        Create data product specification.
        
        Args:
            attributes: Required attributes
            attribute_mapping: Mapping of attributes to datasets
            requirement: Business requirement
            
        Returns:
            Data product specification dictionary
        """
        spec = {
            'business_requirement': requirement,
            'required_attributes': attributes,
            'source_datasets': list(set(
                dataset 
                for datasets in attribute_mapping.values() 
                for dataset in datasets
            )),
            'attribute_sources': attribute_mapping,
            'estimated_records': None,  # Will be calculated during development
            'join_keys': self._identify_join_keys(attributes, attribute_mapping)
        }
        
        return spec
    
    def _identify_join_keys(
        self,
        attributes: List[str],
        attribute_mapping: Dict[str, List[str]]
    ) -> List[str]:
        """
        Identify potential join keys (common identifiers across datasets).
        
        Args:
            attributes: List of attributes
            attribute_mapping: Mapping of attributes to datasets
            
        Returns:
            List of potential join key names
        """
        join_key_candidates = ['id', 'key', 'code', 'number', 'uuid']
        
        # Find attributes that look like identifiers and appear in multiple datasets
        potential_keys = []
        for attr in attributes:
            attr_lower = attr.lower()
            if any(candidate in attr_lower for candidate in join_key_candidates):
                datasets = attribute_mapping.get(attr, [])
                if len(datasets) > 1:
                    potential_keys.append(attr)
        
        return potential_keys


