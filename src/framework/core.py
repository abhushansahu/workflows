"""
Core abstract base classes for the workflow framework.

This module implements the foundational abstractions following SOLID principles:
- Single Responsibility: Each class has one clear purpose
- Open/Closed: Open for extension, closed for modification  
- Liskov Substitution: Subtypes are substitutable for base types
- Interface Segregation: Clients depend only on interfaces they use
- Dependency Inversion: High-level modules depend on abstractions
"""

from abc import ABC, abstractmethod
from typing import Dict, Any, List, Optional, Union
from dataclasses import dataclass
from datetime import datetime
import logging

logger = logging.getLogger(__name__)


@dataclass
class TaskResult:
    """Result of a task execution."""
    success: bool
    data: Dict[str, Any]
    error: Optional[str] = None
    execution_time: Optional[float] = None
    timestamp: datetime = None

    def __post_init__(self):
        if self.timestamp is None:
            self.timestamp = datetime.now()


class Task(ABC):
    """
    Abstract base class for all tasks in the workflow.
    
    Follows Single Responsibility Principle - each task has one clear purpose.
    Follows Open/Closed Principle - new tasks can be added by subclassing.
    """
    
    def __init__(self, name: str, **kwargs):
        self.name = name
        self.config = kwargs
        self.logger = logging.getLogger(f"{__name__}.{self.__class__.__name__}")
    
    @abstractmethod
    def execute(self, context: Dict[str, Any]) -> TaskResult:
        """
        Execute the task with the given context.
        
        Args:
            context: The workflow context containing data and parameters
            
        Returns:
            TaskResult: The result of task execution
        """
        pass
    
    def validate(self) -> bool:
        """
        Validate task configuration.
        
        Returns:
            bool: True if configuration is valid
        """
        return True
    
    def __str__(self) -> str:
        return f"{self.__class__.__name__}(name='{self.name}')"


class Workflow(ABC):
    """
    Abstract base class for workflows.
    
    Follows Dependency Inversion Principle - depends on Task abstraction.
    """
    
    def __init__(self, name: str, config_path: Optional[str] = None):
        self.name = name
        self.config_path = config_path
        self.tasks: List[Task] = []
        self.context: Dict[str, Any] = {}
        self.logger = logging.getLogger(f"{__name__}.{self.__class__.__name__}")
    
    @abstractmethod
    def define(self) -> None:
        """
        Define the workflow structure and tasks.
        This method should be implemented by subclasses to add tasks.
        """
        pass
    
    def add_task(self, task: Task) -> None:
        """
        Add a task to the workflow.
        
        Args:
            task: The task to add
        """
        if not isinstance(task, Task):
            raise ValueError(f"Task must be instance of Task, got {type(task)}")
        self.tasks.append(task)
        self.logger.info(f"Added task: {task}")
    
    def run(self, context: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        Execute the workflow with the given context.
        
        Args:
            context: Optional context data for the workflow
            
        Returns:
            Dict containing workflow results
        """
        if context is None:
            context = {}
        
        self.context = context.copy()
        results = {}
        
        self.logger.info(f"Starting workflow: {self.name}")
        
        for task in self.tasks:
            try:
                self.logger.info(f"Executing task: {task.name}")
                result = task.execute(self.context)
                
                if result.success:
                    # Update context with task results
                    self.context.update(result.data)
                    results[task.name] = result
                    self.logger.info(f"Task {task.name} completed successfully")
                else:
                    self.logger.error(f"Task {task.name} failed: {result.error}")
                    results[task.name] = result
                    break
                    
            except Exception as e:
                self.logger.error(f"Task {task.name} raised exception: {e}")
                results[task.name] = TaskResult(
                    success=False,
                    data={},
                    error=str(e)
                )
                break
        
        self.logger.info(f"Workflow {self.name} completed")
        return results
    
    def validate(self) -> bool:
        """
        Validate the workflow configuration.
        
        Returns:
            bool: True if workflow is valid
        """
        if not self.tasks:
            self.logger.warning("No tasks defined in workflow")
            return False
        
        for task in self.tasks:
            if not task.validate():
                self.logger.error(f"Task {task.name} validation failed")
                return False
        
        return True
    
    def __str__(self) -> str:
        return f"{self.__class__.__name__}(name='{self.name}', tasks={len(self.tasks)})"


class Scheduler(ABC):
    """
    Abstract base class for workflow schedulers.
    
    Follows Interface Segregation Principle - clients depend only on scheduling interface.
    """
    
    def __init__(self):
        self.workflows: Dict[str, Workflow] = {}
        self.logger = logging.getLogger(f"{__name__}.{self.__class__.__name__}")
    
    @abstractmethod
    def register(self, workflow: Workflow, schedule: str) -> bool:
        """
        Register a workflow with the scheduler.
        
        Args:
            workflow: The workflow to register
            schedule: Schedule specification (e.g., cron expression)
            
        Returns:
            bool: True if registration was successful
        """
        pass
    
    @abstractmethod
    def unregister(self, workflow_name: str) -> bool:
        """
        Unregister a workflow from the scheduler.
        
        Args:
            workflow_name: Name of the workflow to unregister
            
        Returns:
            bool: True if unregistration was successful
        """
        pass
    
    @abstractmethod
    def list_scheduled(self) -> List[Dict[str, Any]]:
        """
        List all scheduled workflows.
        
        Returns:
            List of scheduled workflow information
        """
        pass 