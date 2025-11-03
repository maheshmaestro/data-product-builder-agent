"""
Data Handler for managing multiple datasets.
"""
import pandas as pd
import os
from typing import Dict, List, Optional, Any
import logging
from pathlib import Path


class DataHandler:
    """Handles loading and managing multiple datasets."""
    
    def __init__(self, data_path: str = "./data/input"):
        """
        Initialize the data handler.
        
        Args:
            data_path: Path to directory containing input datasets
        """
        self.data_path = Path(data_path)
        self.datasets: Dict[str, pd.DataFrame] = {}
        self.metadata: Dict[str, Dict[str, Any]] = {}
        self.logger = logging.getLogger(__name__)
        
    def load_dataset(self, file_path: str, name: Optional[str] = None) -> pd.DataFrame:
        """
        Load a dataset from file.
        
        Args:
            file_path: Path to the dataset file
            name: Optional name for the dataset (defaults to filename)
            
        Returns:
            Loaded DataFrame
        """
        path = Path(file_path)
        
        if not path.exists():
            raise FileNotFoundError(f"Dataset file not found: {file_path}")
        
        name = name or path.stem
        
        try:
            if path.suffix == '.csv':
                df = pd.read_csv(file_path)
            elif path.suffix in ['.xlsx', '.xls']:
                df = pd.read_excel(file_path)
            elif path.suffix == '.json':
                df = pd.read_json(file_path)
            elif path.suffix == '.parquet':
                df = pd.read_parquet(file_path)
            else:
                raise ValueError(f"Unsupported file format: {path.suffix}")
            
            self.datasets[name] = df
            self._update_metadata(name, df)
            self.logger.info(f"Loaded dataset '{name}' with {len(df)} rows and {len(df.columns)} columns")
            
            return df
            
        except Exception as e:
            self.logger.error(f"Error loading dataset '{file_path}': {str(e)}")
            raise
    
    def load_all_datasets(self, data_path: Optional[str] = None) -> Dict[str, pd.DataFrame]:
        """
        Load all datasets from a directory.
        
        Args:
            data_path: Optional path override
            
        Returns:
            Dictionary of dataset names and DataFrames
        """
        path = Path(data_path) if data_path else self.data_path
        
        if not path.exists():
            self.logger.warning(f"Data path does not exist: {path}")
            return {}
        
        supported_extensions = ['.csv', '.xlsx', '.xls', '.json', '.parquet']
        
        for file_path in path.iterdir():
            if file_path.is_file() and file_path.suffix in supported_extensions:
                try:
                    self.load_dataset(str(file_path))
                except Exception as e:
                    self.logger.error(f"Failed to load {file_path}: {str(e)}")
        
        return self.datasets
    
    def get_dataset(self, name: str) -> Optional[pd.DataFrame]:
        """Get a dataset by name."""
        return self.datasets.get(name)
    
    def list_datasets(self) -> List[str]:
        """List all loaded dataset names."""
        return list(self.datasets.keys())
    
    def get_dataset_info(self, name: str) -> Dict[str, Any]:
        """
        Get information about a dataset.
        
        Args:
            name: Name of the dataset
            
        Returns:
            Dictionary containing dataset metadata
        """
        if name not in self.datasets:
            raise ValueError(f"Dataset '{name}' not found")
        
        df = self.datasets[name]
        return {
            'name': name,
            'shape': df.shape,
            'columns': list(df.columns),
            'dtypes': df.dtypes.to_dict(),
            'null_counts': df.isnull().sum().to_dict(),
            'memory_usage': df.memory_usage(deep=True).sum(),
            'sample': df.head(5).to_dict('records')
        }
    
    def _update_metadata(self, name: str, df: pd.DataFrame):
        """Update metadata for a dataset."""
        self.metadata[name] = {
            'columns': list(df.columns),
            'dtypes': df.dtypes.to_dict(),
            'shape': df.shape,
            'null_counts': df.isnull().sum().to_dict(),
            'column_info': {
                col: {
                    'dtype': str(dtype),
                    'null_count': int(df[col].isnull().sum()),
                    'unique_count': int(df[col].nunique()) if df[col].dtype != 'object' else None,
                    'sample_values': df[col].dropna().head(3).tolist() if df[col].dtype == 'object' else None
                }
                for col, dtype in df.dtypes.items()
            }
        }
    
    def get_all_metadata(self) -> Dict[str, Dict[str, Any]]:
        """Get metadata for all loaded datasets."""
        return self.metadata
    
    def search_columns(self, keyword: str) -> Dict[str, List[str]]:
        """
        Search for columns containing a keyword across all datasets.
        
        Args:
            keyword: Keyword to search for
            
        Returns:
            Dictionary mapping dataset names to matching columns
        """
        results = {}
        keyword_lower = keyword.lower()
        
        for name, df in self.datasets.items():
            matching_cols = [col for col in df.columns if keyword_lower in col.lower()]
            if matching_cols:
                results[name] = matching_cols
        
        return results
    
    def get_column_relationship(self, column_name: str) -> List[str]:
        """
        Find datasets that contain a specific column.
        
        Args:
            column_name: Name of the column to search for
            
        Returns:
            List of dataset names containing the column
        """
        datasets_with_column = []
        
        for name, df in self.datasets.items():
            if column_name in df.columns:
                datasets_with_column.append(name)
        
        return datasets_with_column


