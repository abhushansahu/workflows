"""
Unit tests for core framework components.

This module tests the abstract base classes and core functionality
of the workflow framework.
"""

import pytest
import logging
from datetime import datetime
from unittest.mock import Mock, patch

from src.framework.core import Task, Workflow, Scheduler, TaskResult


class MockTask(Task):
    """Mock task for testing."""
    
    def execute(self, context):
        return TaskResult(
            success=True,
            data={'mock_result': 'test_data'},
            execution_time=1.0
        )


class MockWorkflow(Workflow):
    """Mock workflow for testing."""
    
    def define(self):
        self.add_task(MockTask("test_task"))


class MockScheduler(Scheduler):
    """Mock scheduler for testing."""
    
    def register(self, workflow, schedule):
        return True
    
    def unregister(self, workflow_name):
        return True
    
    def list_scheduled(self):
        return [{'name': 'test_workflow', 'schedule': '0 2 * * *'}]


class TestTaskResult:
    """Test TaskResult class."""
    
    def test_task_result_creation(self):
        """Test TaskResult creation with default values."""
        result = TaskResult(success=True, data={'test': 'data'})
        
        assert result.success is True
        assert result.data == {'test': 'data'}
        assert result.error is None
        assert result.execution_time is None
        assert isinstance(result.timestamp, datetime)
    
    def test_task_result_with_all_values(self):
        """Test TaskResult creation with all values specified."""
        timestamp = datetime.now()
        result = TaskResult(
            success=False,
            data={'error': 'test'},
            error="Test error",
            execution_time=2.5,
            timestamp=timestamp
        )
        
        assert result.success is False
        assert result.data == {'error': 'test'}
        assert result.error == "Test error"
        assert result.execution_time == 2.5
        assert result.timestamp == timestamp


class TestTask:
    """Test Task abstract base class."""
    
    def test_task_creation(self):
        """Test task creation with name and config."""
        task = MockTask("test_task", param1="value1", param2="value2")
        
        assert task.name == "test_task"
        assert task.config == {"param1": "value1", "param2": "value2"}
        assert isinstance(task.logger, logging.Logger)
    
    def test_task_validation(self):
        """Test task validation method."""
        task = MockTask("test_task")
        
        # Default validation should pass
        assert task.validate() is True
    
    def test_task_string_representation(self):
        """Test task string representation."""
        task = MockTask("test_task")
        
        assert str(task) == "MockTask(name='test_task')"
    
    def test_task_execution(self):
        """Test task execution."""
        task = MockTask("test_task")
        context = {'input': 'test_data'}
        
        result = task.execute(context)
        
        assert isinstance(result, TaskResult)
        assert result.success is True
        assert result.data == {'mock_result': 'test_data'}
        assert result.execution_time == 1.0


class TestWorkflow:
    """Test Workflow abstract base class."""
    
    def test_workflow_creation(self):
        """Test workflow creation."""
        workflow = MockWorkflow("test_workflow", "config.yaml")
        
        assert workflow.name == "test_workflow"
        assert workflow.config_path == "config.yaml"
        assert workflow.tasks == []
        assert workflow.context == {}
        assert isinstance(workflow.logger, logging.Logger)
    
    def test_workflow_add_task(self):
        """Test adding tasks to workflow."""
        workflow = MockWorkflow("test_workflow")
        task = MockTask("test_task")
        
        workflow.add_task(task)
        
        assert len(workflow.tasks) == 1
        assert workflow.tasks[0] == task
    
    def test_workflow_add_invalid_task(self):
        """Test adding invalid task type."""
        workflow = MockWorkflow("test_workflow")
        
        with pytest.raises(ValueError, match="Task must be instance of Task"):
            workflow.add_task("not_a_task")
    
    def test_workflow_run(self):
        """Test workflow execution."""
        workflow = MockWorkflow("test_workflow")
        workflow.define()  # This adds a mock task
        
        context = {'input': 'test_data'}
        results = workflow.run(context)
        
        assert len(results) == 1
        assert 'test_task' in results
        assert results['test_task'].success is True
    
    def test_workflow_run_with_failing_task(self):
        """Test workflow execution with failing task."""
        class FailingTask(MockTask):
            def execute(self, context):
                return TaskResult(
                    success=False,
                    data={},
                    error="Task failed"
                )
        
        workflow = MockWorkflow("test_workflow")
        workflow.add_task(FailingTask("failing_task"))
        
        results = workflow.run()
        
        assert len(results) == 1
        assert 'failing_task' in results
        assert results['failing_task'].success is False
        assert results['failing_task'].error == "Task failed"
    
    def test_workflow_validation(self):
        """Test workflow validation."""
        workflow = MockWorkflow("test_workflow")
        
        # Empty workflow should fail validation
        assert workflow.validate() is False
        
        # Workflow with tasks should pass validation
        workflow.define()
        assert workflow.validate() is True
    
    def test_workflow_string_representation(self):
        """Test workflow string representation."""
        workflow = MockWorkflow("test_workflow")
        workflow.define()
        
        assert str(workflow) == "MockWorkflow(name='test_workflow', tasks=1)"


class TestScheduler:
    """Test Scheduler abstract base class."""
    
    def test_scheduler_creation(self):
        """Test scheduler creation."""
        scheduler = MockScheduler()
        
        assert scheduler.workflows == {}
        assert isinstance(scheduler.logger, logging.Logger)
    
    def test_scheduler_register(self):
        """Test workflow registration."""
        scheduler = MockScheduler()
        workflow = MockWorkflow("test_workflow")
        
        result = scheduler.register(workflow, "0 2 * * *")
        
        assert result is True
    
    def test_scheduler_unregister(self):
        """Test workflow unregistration."""
        scheduler = MockScheduler()
        
        result = scheduler.unregister("test_workflow")
        
        assert result is True
    
    def test_scheduler_list_scheduled(self):
        """Test listing scheduled workflows."""
        scheduler = MockScheduler()
        
        scheduled = scheduler.list_scheduled()
        
        assert len(scheduled) == 1
        assert scheduled[0]['name'] == 'test_workflow'
        assert scheduled[0]['schedule'] == '0 2 * * *'


class TestTaskExecution:
    """Test task execution scenarios."""
    
    def test_task_execution_with_context(self):
        """Test task execution with context data."""
        task = MockTask("test_task")
        context = {
            'input_data': 'test_input',
            'parameters': {'param1': 'value1'}
        }
        
        result = task.execute(context)
        
        assert result.success is True
        assert 'mock_result' in result.data
    
    def test_task_execution_with_exception(self):
        """Test task execution that raises an exception."""
        class ExceptionTask(MockTask):
            def execute(self, context):
                raise ValueError("Test exception")
        
        task = ExceptionTask("exception_task")
        
        with pytest.raises(ValueError, match="Test exception"):
            task.execute({})
    
    def test_workflow_execution_order(self):
        """Test that workflow executes tasks in order."""
        execution_order = []
        
        class OrderedTask(MockTask):
            def execute(self, context):
                execution_order.append(self.name)
                return super().execute(context)
        
        workflow = MockWorkflow("test_workflow")
        workflow.add_task(OrderedTask("task1"))
        workflow.add_task(OrderedTask("task2"))
        workflow.add_task(OrderedTask("task3"))
        
        workflow.run()
        
        assert execution_order == ["task1", "task2", "task3"]
    
    def test_workflow_context_passing(self):
        """Test that context is passed between tasks."""
        class ContextTask(MockTask):
            def execute(self, context):
                # Add task-specific data to context
                context[f'{self.name}_result'] = f'result_from_{self.name}'
                return super().execute(context)
        
        workflow = MockWorkflow("test_workflow")
        workflow.add_task(ContextTask("task1"))
        workflow.add_task(ContextTask("task2"))
        
        initial_context = {'initial': 'data'}
        results = workflow.run(initial_context)
        
        # Check that context was updated
        assert 'task1_result' in workflow.context
        assert 'task2_result' in workflow.context
        assert workflow.context['initial'] == 'data' 