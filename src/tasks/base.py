"""
Base task implementations for the workflow framework.

This module provides the base ConfigurableTask class and common utilities
for task implementations.
"""

from typing import Dict, Any, Optional
import logging
from datetime import datetime

from ..framework.notebook import ConfigurableTask
from ..framework.core import TaskResult

logger = logging.getLogger(__name__)


class BaseTask(ConfigurableTask):
    """
    Base class for all task implementations.
    
    Provides common functionality and utilities for task implementations.
    """
    
    def __init__(self, name: str, **kwargs):
        super().__init__(name, **kwargs)
        self.start_time: Optional[datetime] = None
        self.end_time: Optional[datetime] = None
    
    def execute(self, context: Dict[str, Any]) -> TaskResult:
        """
        Execute the task with timing and error handling.
        
        Args:
            context: Workflow context
            
        Returns:
            TaskResult: Task execution result
        """
        self.start_time = datetime.now()
        
        try:
            self.logger.info(f"Starting task: {self.name}")
            
            # Validate task before execution
            if not self.validate():
                raise ValueError(f"Task {self.name} validation failed")
            
            # Execute the task
            result_data = self._execute(context)
            
            self.end_time = datetime.now()
            execution_time = (self.end_time - self.start_time).total_seconds()
            
            self.logger.info(f"Task {self.name} completed successfully in {execution_time:.2f}s")
            
            return TaskResult(
                success=True,
                data=result_data,
                execution_time=execution_time
            )
            
        except Exception as e:
            self.end_time = datetime.now()
            execution_time = (self.end_time - self.start_time).total_seconds() if self.start_time else None
            
            self.logger.error(f"Task {self.name} failed after {execution_time:.2f}s: {e}")
            
            return TaskResult(
                success=False,
                data={},
                error=str(e),
                execution_time=execution_time
            )
    
    def _execute(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute the task logic.
        
        This method should be implemented by subclasses.
        
        Args:
            context: Workflow context
            
        Returns:
            Dict containing task results
        """
        raise NotImplementedError("Subclasses must implement _execute")
    
    def _validate_config(self) -> None:
        """
        Validate task configuration.
        
        Override in subclasses to add specific validation.
        """
        pass
    
    def get_context_value(self, context: Dict[str, Any], key: str, default: Any = None) -> Any:
        """
        Get a value from the workflow context.
        
        Args:
            context: Workflow context
            key: Key to retrieve
            default: Default value if key not found
            
        Returns:
            Value from context or default
        """
        return context.get(key, default)
    
    def require_context_value(self, context: Dict[str, Any], key: str) -> Any:
        """
        Get a required value from the workflow context.
        
        Args:
            context: Workflow context
            key: Key to retrieve
            
        Returns:
            Value from context
            
        Raises:
            ValueError: If key is not found in context
        """
        value = self.get_context_value(context, key)
        if value is None:
            raise ValueError(f"Required context value '{key}' not found")
        return value
    
    def update_context(self, context: Dict[str, Any], **updates) -> None:
        """
        Update the workflow context with new values.
        
        Args:
            context: Workflow context to update
            **updates: Key-value pairs to add to context
        """
        context.update(updates)
        self.logger.debug(f"Updated context with: {list(updates.keys())}")
    
    def log_progress(self, message: str, level: str = "info") -> None:
        """
        Log progress message with task context.
        
        Args:
            message: Progress message
            level: Log level (debug, info, warning, error)
        """
        log_method = getattr(self.logger, level, self.logger.info)
        log_method(f"[{self.name}] {message}")
    
    def get_execution_time(self) -> Optional[float]:
        """
        Get the execution time of the task.
        
        Returns:
            Execution time in seconds, or None if not completed
        """
        if self.start_time and self.end_time:
            return (self.end_time - self.start_time).total_seconds()
        return None 