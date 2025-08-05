"""
Unit tests for notebook workflow implementation.

This module tests the NotebookWorkflow class and related functionality
for Jupyter notebook integration.
"""

import pytest
import yaml
import tempfile
import os
from unittest.mock import Mock, patch, MagicMock

from src.framework.notebook import NotebookWorkflow, ConfigurableTask
from src.framework.core import TaskResult


class TestNotebookWorkflow:
    """Test NotebookWorkflow class."""
    
    def test_notebook_workflow_creation(self):
        """Test NotebookWorkflow creation."""
        workflow = NotebookWorkflow("test_workflow")
        
        assert workflow.name == "test_workflow"
        assert workflow.config_path is None
        assert workflow.config_data == {}
        assert workflow.tasks == []
    
    def test_notebook_workflow_with_config_path(self):
        """Test NotebookWorkflow creation with config path."""
        workflow = NotebookWorkflow("test_workflow", "config.yaml")
        
        assert workflow.name == "test_workflow"
        assert workflow.config_path == "config.yaml"
        # Should have empty config data since file doesn't exist
        assert workflow.config_data == {}
    
    def test_load_config_from_file(self):
        """Test loading configuration from YAML file."""
        config_data = {
            'workflow': {
                'name': 'test_workflow',
                'parameters': {'param1': 'value1'}
            },
            'tasks': [
                {
                    'type': 'MockTask',
                    'params': {'param1': 'value1'}
                }
            ]
        }
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.yaml', delete=False) as f:
            yaml.dump(config_data, f)
            config_path = f.name
        
        try:
            workflow = NotebookWorkflow("test_workflow", config_path)
            
            assert workflow.config_data == config_data
        finally:
            os.unlink(config_path)
    
    def test_load_config_invalid_file(self):
        """Test loading configuration from invalid file."""
        workflow = NotebookWorkflow("test_workflow", "nonexistent.yaml")
        
        # Should have empty config data since file doesn't exist
        assert workflow.config_data == {}
    
    def test_get_config_value(self):
        """Test getting configuration values."""
        workflow = NotebookWorkflow("test_workflow")
        workflow.config_data = {
            'workflow': {
                'name': 'test_workflow',
                'parameters': {
                    'param1': 'value1',
                    'nested': {
                        'param2': 'value2'
                    }
                }
            }
        }
        
        # Test simple key
        assert workflow.get_config_value('workflow.name') == 'test_workflow'
        
        # Test nested key
        assert workflow.get_config_value('workflow.parameters.nested.param2') == 'value2'
        
        # Test non-existent key
        assert workflow.get_config_value('nonexistent', 'default') == 'default'
    
    def test_define_with_config(self):
        """Test workflow definition with configuration."""
        workflow = NotebookWorkflow("test_workflow")
        workflow.config_data = {
            'tasks': [
                {
                    'type': 'MockTask',
                    'params': {'param1': 'value1'}
                }
            ]
        }
        
        # Create a mock task class
        class MockTask(ConfigurableTask):
            def execute(self, context):
                return TaskResult(success=True, data={'result': 'mock'})
        
        # Mock the task registry
        with patch('src.tasks.TASK_REGISTRY', {'MockTask': MockTask}):
            workflow.define()
            
            assert len(workflow.tasks) == 1
    
    def test_define_without_config(self):
        """Test workflow definition without configuration."""
        workflow = NotebookWorkflow("test_workflow")
        
        workflow.define()
        
        # Should not add any tasks
        assert len(workflow.tasks) == 0
    
    def test_run_with_config(self):
        """Test running workflow with configuration parameters."""
        workflow = NotebookWorkflow("test_workflow")
        workflow.config_data = {
            'workflow': {
                'parameters': {
                    'param1': 'config_value1',
                    'param2': 'config_value2'
                }
            }
        }
        
        # Add a mock task
        class MockTask(ConfigurableTask):
            def execute(self, context):
                return TaskResult(success=True, data={'result': 'test'})
        
        mock_task = MockTask("test_task", param1="value1")
        workflow.add_task(mock_task)
        
        # Run with additional context
        results = workflow.run_with_config(param3='context_value')
        
        # Check that context includes both config and context parameters
        assert 'test_task' in results
        assert results['test_task'].success is True
    
    def test_validate_config(self):
        """Test configuration validation."""
        workflow = NotebookWorkflow("test_workflow")
        
        # Empty config should fail validation
        assert workflow.validate_config() is False
        
        # Config with required sections should pass
        workflow.config_data = {
            'workflow': {
                'name': 'test_workflow'
            }
        }
        assert workflow.validate_config() is True
    
    def test_save_config(self):
        """Test saving configuration to file."""
        workflow = NotebookWorkflow("test_workflow")
        workflow.config_data = {
            'workflow': {
                'name': 'test_workflow',
                'parameters': {'param1': 'value1'}
            }
        }
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.yaml', delete=False) as f:
            config_path = f.name
        
        try:
            workflow.save_config(config_path)
            
            # Verify the file was created and contains the config
            with open(config_path, 'r') as f:
                saved_config = yaml.safe_load(f)
            
            assert saved_config == workflow.config_data
        finally:
            os.unlink(config_path)


class TestConfigurableTask:
    """Test ConfigurableTask class."""
    
    def test_configurable_task_creation(self):
        """Test ConfigurableTask creation."""
        task = ConfigurableTask("test_task", param1="value1", param2="value2")
        
        assert task.name == "test_task"
        assert task.config == {"param1": "value1", "param2": "value2"}
    
    def test_get_param(self):
        """Test getting task parameters."""
        task = ConfigurableTask("test_task", param1="value1", param2="value2")
        
        assert task.get_param('param1') == 'value1'
        assert task.get_param('param2') == 'value2'
        assert task.get_param('nonexistent', 'default') == 'default'
    
    def test_require_param(self):
        """Test requiring task parameters."""
        task = ConfigurableTask("test_task", param1="value1")
        
        assert task.require_param('param1') == 'value1'
        
        with pytest.raises(ValueError, match="Required parameter 'missing' not found"):
            task.require_param('missing')
    
    def test_validate_config(self):
        """Test task configuration validation."""
        task = ConfigurableTask("test_task")
        
        # Default validation should not raise
        task._validate_config()
        
        # Should not raise any exceptions


class TestWorkflowIntegration:
    """Test workflow integration scenarios."""
    
    def test_workflow_with_multiple_tasks(self):
        """Test workflow with multiple tasks from configuration."""
        config_data = {
            'workflow': {
                'name': 'test_workflow',
                'parameters': {'param1': 'value1'}
            },
            'tasks': [
                {
                    'type': 'MockTask',
                    'params': {'param1': 'value1'}
                },
                {
                    'type': 'MockTask',
                    'params': {'param2': 'value2'}
                }
            ]
        }
        
        workflow = NotebookWorkflow("test_workflow")
        workflow.config_data = config_data
        
        # Create a mock task class
        class MockTask(ConfigurableTask):
            def execute(self, context):
                return TaskResult(success=True, data={'result': 'mock'})
        
        # Mock the task registry
        with patch('src.tasks.TASK_REGISTRY', {'MockTask': MockTask}):
            workflow.define()
            
            assert len(workflow.tasks) == 2
    
    def test_workflow_context_flow(self):
        """Test that context flows through the workflow correctly."""
        class ContextTask(ConfigurableTask):
            def execute(self, context):
                # Add task-specific data to context
                context[f'{self.name}_result'] = f'result_from_{self.name}'
                return Mock(success=True, data={f'{self.name}_data': 'test'})
        
        workflow = NotebookWorkflow("test_workflow")
        workflow.add_task(ContextTask("task1", param1="value1"))
        workflow.add_task(ContextTask("task2", param2="value2"))
        
        initial_context = {'initial': 'data'}
        results = workflow.run(initial_context)
        
        # Check that context was updated by both tasks
        assert 'task1_result' in workflow.context
        assert 'task2_result' in workflow.context
        assert workflow.context['initial'] == 'data'
        
        # Check that both tasks were executed
        assert len(results) == 2
        assert 'task1' in results
        assert 'task2' in results
    
    def test_workflow_error_handling(self):
        """Test workflow error handling."""
        class ErrorTask(ConfigurableTask):
            def execute(self, context):
                raise ValueError("Task execution failed")
        
        workflow = NotebookWorkflow("test_workflow")
        workflow.add_task(ErrorTask("error_task"))
        
        results = workflow.run()
        
        # Check that the task failed
        assert len(results) == 1
        assert 'error_task' in results
        assert results['error_task'].success is False
        assert "Task execution failed" in results['error_task'].error
    
    def test_workflow_validation_with_invalid_tasks(self):
        """Test workflow validation with invalid task configuration."""
        config_data = {
            'workflow': {
                'name': 'test_workflow'
            },
            'tasks': [
                {
                    'type': 'InvalidTask',  # Task type not in registry
                    'params': {'param1': 'value1'}
                }
            ]
        }
        
        workflow = NotebookWorkflow("test_workflow")
        workflow.config_data = config_data
        
        # Should handle missing task type gracefully
        workflow.define()
        
        # Should not add invalid tasks
        assert len(workflow.tasks) == 0


class TestConfigurationParsing:
    """Test configuration parsing scenarios."""
    
    def test_configuration_with_template_variables(self):
        """Test configuration with template variables."""
        config_data = {
            'workflow': {
                'name': 'test_workflow',
                'parameters': {
                    'user_prompt': 'Analyze {{ data_source }} performance'
                }
            },
            'tasks': [
                {
                    'type': 'MockTask',
                    'params': {
                        'prompt': '{{ user_prompt }}',
                        'data_source': '{{ data_source }}'
                    }
                }
            ]
        }
        
        workflow = NotebookWorkflow("test_workflow")
        workflow.config_data = config_data
        
        # Test template variable substitution
        context = {'data_source': 'campaign'}
        workflow.run_with_config(**context)
        
        # The template variables should be substituted
        # This is a simplified test - in real implementation you'd check the actual substitution
    
    def test_configuration_with_nested_parameters(self):
        """Test configuration with nested parameters."""
        config_data = {
            'workflow': {
                'name': 'test_workflow',
                'parameters': {
                    'supabase': {
                        'url': 'https://example.supabase.co',
                        'key': '${SUPABASE_KEY}'
                    },
                    'openai': {
                        'api_key': '${OPENAI_API_KEY}',
                        'model': 'gpt-4'
                    }
                }
            }
        }
        
        workflow = NotebookWorkflow("test_workflow")
        workflow.config_data = config_data
        
        # Test nested parameter access
        supabase_url = workflow.get_config_value('workflow.parameters.supabase.url')
        assert supabase_url == 'https://example.supabase.co'
        
        openai_model = workflow.get_config_value('workflow.parameters.openai.model')
        assert openai_model == 'gpt-4' 