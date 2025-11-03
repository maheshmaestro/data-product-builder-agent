"""
Base Agent class for all specialized agents in the data product builder.
"""
from abc import ABC, abstractmethod
from typing import Dict, Any, List, Optional
import logging
from datetime import datetime


class BaseAgent(ABC):
    """Base class for all agents in the data product system."""
    
    def __init__(self, name: str, config: Optional[Dict[str, Any]] = None):
        """
        Initialize the base agent.
        
        Args:
            name: Name of the agent
            config: Configuration dictionary for the agent
        """
        self.name = name
        self.config = config or {}
        self.logger = logging.getLogger(f"{__name__}.{name}")
        self.status = "idle"
        self.results = {}
        
    @abstractmethod
    def execute(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute the agent's main task.
        
        Args:
            context: Context dictionary containing necessary information
            
        Returns:
            Dictionary containing results of the execution
        """
        pass
    
    def log(self, message: str, level: str = "INFO"):
        """Log a message with timestamp."""
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        log_message = f"[{timestamp}] [{self.name}] {message}"
        
        if level == "INFO":
            self.logger.info(message)
        elif level == "DEBUG":
            self.logger.debug(message)
        elif level == "WARNING":
            self.logger.warning(message)
        elif level == "ERROR":
            self.logger.error(message)
        
        print(log_message)
    
    def update_status(self, status: str):
        """Update the agent's status."""
        self.status = status
        self.log(f"Status updated to: {status}")
    
    def get_results(self) -> Dict[str, Any]:
        """Get the results from the agent's execution."""
        return self.results
    
    def validate_input(self, context: Dict[str, Any], required_keys: List[str]) -> bool:
        """
        Validate that required keys are present in context.
        
        Args:
            context: Context dictionary to validate
            required_keys: List of required keys
            
        Returns:
            True if all required keys are present, False otherwise
        """
        missing_keys = [key for key in required_keys if key not in context]
        if missing_keys:
            self.log(f"Missing required keys: {missing_keys}", "ERROR")
            return False
        return True


