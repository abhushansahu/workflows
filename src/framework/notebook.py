"""
Notebook workflow implementation for Jupyter integration.

This module provides the NotebookWorkflow class that allows defining workflows
directly in Jupyter notebooks with YAML configuration support.
"""

import yaml
import os
from typing import Dict, Any, Optional
from pathlib import Path
import logging

from .core import Workflow, Task, TaskResult

logger = logging.getLogger(__name__)


class NotebookWorkflow(Workflow):
    """
    Workflow implementation designed for Jupyter notebook usage.
    
    Supports YAML configuration files and provides a clean interface
    for defining workflows in notebooks.
    """
    
    def __init__(self, name: str, config_path: Optional[str] = None):
        super().__init__(name, config_path)
        self.config_data: Dict[str, Any] = {}
        
        if config_path:
            self.load_config(config_path)
    
    def load_config(self, config_path: str) -> None:
        """
        Load configuration from YAML file.
        
        Args:
            config_path: Path to the YAML configuration file
        """
        try:
            with open(config_path, 'r') as f:
                self.config_data = yaml.safe_load(f)
            self.logger.info(f"Loaded configuration from {config_path}")
        except FileNotFoundError:
            self.logger.warning(f"Configuration file {config_path} not found, using empty config")
            self.config_data = {}
        except Exception as e:
            self.logger.error(f"Failed to load configuration from {config_path}: {e}")
            self.config_data = {}
    
    def get_config_value(self, key: str, default: Any = None) -> Any:
        """
        Get a value from the configuration.
        
        Args:
            key: Configuration key (supports dot notation)
            default: Default value if key not found
            
        Returns:
            Configuration value
        """
        keys = key.split('.')
        value = self.config_data
        
        for k in keys:
            if isinstance(value, dict) and k in value:
                value = value[k]
            else:
                return default
        
        return value
    
    def define(self) -> None:
        """
        Define the workflow structure.
        
        This method should be overridden by subclasses to add tasks.
        The base implementation loads tasks from configuration if available.
        """
        if self.config_data and 'tasks' in self.config_data:
            self._load_tasks_from_config()
        else:
            self.logger.info("No tasks defined in configuration, workflow will be empty")
    
    def _load_tasks_from_config(self) -> None:
        """
        Load tasks from configuration data.
        """
        tasks_config = self.config_data.get('tasks', [])
        
        for task_config in tasks_config:
            task_type = task_config.get('type')
            task_params = task_config.get('params', {})
            
            if not task_type:
                self.logger.warning("Task configuration missing 'type' field")
                continue
            
            try:
                # Import task class dynamically
                task_class = self._import_task_class(task_type)
                
                # Create task with name and parameters
                task_name = task_params.get('name', f"{task_type.lower()}_task")
                
                # Remove name from params to avoid duplicate
                task_params_without_name = {k: v for k, v in task_params.items() if k != 'name'}
                
                task = task_class(name=task_name, **task_params_without_name)
                self.add_task(task)
                
            except Exception as e:
                self.logger.error(f"Failed to create task {task_type}: {e}")
    
    def _import_task_class(self, task_type: str) -> type:
        """
        Import a task class by name.
        
        Args:
            task_type: Name of the task class
            
        Returns:
            Task class
        """
        # Import TASK_REGISTRY from tasks module
        from ..tasks import TASK_REGISTRY
        
        if task_type not in TASK_REGISTRY:
            raise ValueError(f"Unknown task type: {task_type}")
        
        return TASK_REGISTRY[task_type]
    
    def run_with_config(self, **kwargs) -> Dict[str, Any]:
        """
        Run the workflow with configuration parameters.
        
        Args:
            **kwargs: Additional context parameters
            
        Returns:
            Workflow results
        """
        # Merge configuration parameters with kwargs
        workflow_params = self.config_data.get('workflow', {}).get('parameters', {})
        context = {**workflow_params, **kwargs}
        
        return self.run(context)
    
    def validate_config(self) -> bool:
        """
        Validate the workflow configuration.
        
        Returns:
            bool: True if configuration is valid
        """
        if not self.config_data:
            self.logger.warning("No configuration data loaded")
            return False
        
        required_sections = ['workflow']
        for section in required_sections:
            if section not in self.config_data:
                self.logger.error(f"Missing required configuration section: {section}")
                return False
        
        return True
    
    def save_config(self, config_path: str) -> None:
        """
        Save the current configuration to a YAML file.
        
        Args:
            config_path: Path to save the configuration
        """
        try:
            with open(config_path, 'w') as f:
                yaml.dump(self.config_data, f, default_flow_style=False)
            self.logger.info(f"Saved configuration to {config_path}")
        except Exception as e:
            self.logger.error(f"Failed to save configuration to {config_path}: {e}")
            raise


class ConfigurableTask(Task):
    """
    Base class for tasks that can be configured via YAML.
    
    Provides common functionality for configuration-based tasks.
    """
    
    def __init__(self, name: str, **kwargs):
        super().__init__(name, **kwargs)
        self._validate_config()
    
    def execute(self, context: Dict[str, Any]) -> TaskResult:
        """
        Execute the task with the given context.
        
        This is a default implementation that subclasses should override.
        
        Args:
            context: The workflow context containing data and parameters
            
        Returns:
            TaskResult: The result of task execution
        """
        # Default implementation - subclasses should override
        return TaskResult(
            success=True,
            data={'message': f'Task {self.name} executed successfully'},
            execution_time=0.0
        )
    
    def _validate_config(self) -> None:
        """
        Validate task configuration.
        Override in subclasses to add specific validation.
        """
        pass
    
    def get_param(self, key: str, default: Any = None) -> Any:
        """
        Get a parameter from the task configuration.
        
        Args:
            key: Parameter key
            default: Default value if key not found
            
        Returns:
            Parameter value
        """
        return self.config.get(key, default)
    
    def require_param(self, key: str) -> Any:
        """
        Get a required parameter from the task configuration.
        
        Args:
            key: Parameter key
            
        Returns:
            Parameter value
            
        Raises:
            ValueError: If parameter is missing
        """
        value = self.get_param(key)
        if value is None:
            raise ValueError(f"Required parameter '{key}' not found in task configuration")
        return value 