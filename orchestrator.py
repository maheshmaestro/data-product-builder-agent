"""
Orchestrator - Coordinates all agents to build data products.
"""
import yaml
import logging
from pathlib import Path
from typing import Dict, Any, Optional, List
from agents import (
    AnalysisAgent,
    DeveloperAgent,
    TestingAgent,
    VerificationAgent,
    DataHandler
)


class DataProductOrchestrator:
    """Orchestrator that coordinates all agents to build data products."""
    
    def __init__(self, config_path: Optional[str] = None):
        """
        Initialize the orchestrator.
        
        Args:
            config_path: Path to configuration YAML file
        """
        self.config = self._load_config(config_path)
        self._setup_logging()
        
        # Initialize data handler
        data_config = self.config.get('data', {})
        self.data_handler = DataHandler(
            data_path=data_config.get('input_path', './data/input')
        )
        
        # Initialize agents
        agents_config = self.config.get('agents', {})
        self.analysis_agent = AnalysisAgent(agents_config.get('analysis', {}))
        self.developer_agent = DeveloperAgent(agents_config.get('developer', {}))
        self.testing_agent = TestingAgent(agents_config.get('testing', {}))
        self.verification_agent = VerificationAgent(agents_config.get('verification', {}))
        
        self.logger = logging.getLogger(__name__)
        
    def _load_config(self, config_path: Optional[str]) -> Dict[str, Any]:
        """Load configuration from YAML file."""
        if config_path is None:
            config_path = './config.yaml'
        
        config_file = Path(config_path)
        if not config_file.exists():
            self.logger.warning(f"Config file not found: {config_path}, using defaults")
            return {}
        
        try:
            with open(config_file, 'r') as f:
                return yaml.safe_load(f) or {}
        except Exception as e:
            self.logger.error(f"Error loading config: {str(e)}")
            return {}
    
    def _setup_logging(self):
        """Setup logging configuration."""
        log_config = self.config.get('logging', {})
        log_level = log_config.get('level', 'INFO')
        log_file = log_config.get('file', './logs/data_product_builder.log')
        
        # Create logs directory
        Path(log_file).parent.mkdir(parents=True, exist_ok=True)
        
        logging.basicConfig(
            level=getattr(logging, log_level.upper()),
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler(log_file),
                logging.StreamHandler()
            ]
        )
    
    def build_data_product(
        self,
        business_requirement: str,
        datasets: Optional[List[str]] = None,
        product_name: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Build a data product from multiple datasets based on business requirement.
        
        Args:
            business_requirement: Description of the business need
            datasets: Optional list of dataset file paths to load
            product_name: Optional name for the output data product
            
        Returns:
            Dictionary containing results from all agents
        """
        self.logger.info("=" * 80)
        self.logger.info("Starting Data Product Building Process")
        self.logger.info("=" * 80)
        
        results = {
            'business_requirement': business_requirement,
            'product_name': product_name or 'data_product',
            'steps': {}
        }
        
        try:
            # Step 1: Load datasets
            self.logger.info("\n[STEP 1] Loading datasets...")
            if datasets:
                for dataset_path in datasets:
                    self.data_handler.load_dataset(dataset_path)
            else:
                self.data_handler.load_all_datasets()
            
            loaded_datasets = self.data_handler.list_datasets()
            self.logger.info(f"Loaded {len(loaded_datasets)} datasets: {loaded_datasets}")
            results['loaded_datasets'] = loaded_datasets
            
            # Step 2: Analysis Agent
            self.logger.info("\n[STEP 2] Running Analysis Agent...")
            analysis_context = {
                'business_requirement': business_requirement,
                'data_handler': self.data_handler
            }
            analysis_results = self.analysis_agent.execute(analysis_context)
            results['steps']['analysis'] = analysis_results
            
            if 'error' in analysis_results:
                self.logger.error("Analysis failed, stopping process")
                return results
            
            data_product_spec = analysis_results.get('data_product_spec', {})
            self.logger.info(f"Analysis complete: {len(analysis_results.get('required_attributes', []))} attributes identified")
            
            # Step 3: Developer Agent
            self.logger.info("\n[STEP 3] Running Developer Agent...")
            output_path = self.config.get('data', {}).get('output_path', './data/output')
            developer_context = {
                'data_product_spec': data_product_spec,
                'data_handler': self.data_handler,
                'output_path': output_path,
                'product_name': product_name or 'data_product',
                'business_requirement': business_requirement
            }
            developer_results = self.developer_agent.execute(developer_context)
            results['steps']['development'] = developer_results
            
            if 'error' in developer_results:
                self.logger.error("Development failed, stopping process")
                return results
            
            data_product_file = developer_results.get('output_file')
            self.logger.info(f"Development complete: {data_product_file}")
            
            # Step 4: Testing Agent
            self.logger.info("\n[STEP 4] Running Testing Agent...")
            testing_context = {
                'data_product_file': data_product_file,
                'data_product_spec': data_product_spec
            }
            testing_results = self.testing_agent.execute(testing_context)
            results['steps']['testing'] = testing_results
            
            if 'error' in testing_results:
                self.logger.error("Testing failed")
            else:
                test_passed = testing_results.get('passed', False)
                test_score = testing_results.get('overall_score', 0)
                self.logger.info(f"Testing complete: {'PASSED' if test_passed else 'FAILED'} (Score: {test_score:.2%})")
            
            # Step 5: Verification Agent
            self.logger.info("\n[STEP 5] Running Verification Agent...")
            verification_context = {
                'data_product_file': data_product_file,
                'data_product_spec': data_product_spec,
                'business_requirement': business_requirement
            }
            verification_results = self.verification_agent.execute(verification_context)
            results['steps']['verification'] = verification_results
            
            if 'error' in verification_results:
                self.logger.error("Verification failed")
            else:
                verification_passed = verification_results.get('passed', False)
                verification_score = verification_results.get('verification_score', 0)
                self.logger.info(f"Verification complete: {'VERIFIED' if verification_passed else 'NOT VERIFIED'} (Score: {verification_score:.2%})")
            
            # Summary
            results['summary'] = {
                'data_product_file': data_product_file,
                'test_passed': testing_results.get('passed', False) if 'error' not in testing_results else False,
                'verification_passed': verification_results.get('passed', False) if 'error' not in verification_results else False,
                'test_score': testing_results.get('overall_score', 0) if 'error' not in testing_results else 0,
                'verification_score': verification_results.get('verification_score', 0) if 'error' not in verification_results else 0
            }
            
            self.logger.info("\n" + "=" * 80)
            self.logger.info("Data Product Building Process Complete")
            self.logger.info("=" * 80)
            self.logger.info(f"Data Product: {data_product_file}")
            self.logger.info(f"Test Status: {'PASSED' if results['summary']['test_passed'] else 'FAILED'}")
            self.logger.info(f"Verification Status: {'VERIFIED' if results['summary']['verification_passed'] else 'NOT VERIFIED'}")
            
        except Exception as e:
            self.logger.error(f"Error in build process: {str(e)}", exc_info=True)
            results['error'] = str(e)
        
        return results
    
    def get_dataset_info(self, dataset_name: Optional[str] = None) -> Dict[str, Any]:
        """
        Get information about loaded datasets.
        
        Args:
            dataset_name: Optional specific dataset name, otherwise returns all
            
        Returns:
            Dictionary containing dataset information
        """
        if dataset_name:
            return self.data_handler.get_dataset_info(dataset_name)
        else:
            return self.data_handler.get_all_metadata()

