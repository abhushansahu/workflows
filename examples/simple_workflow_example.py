#!/usr/bin/env python3
"""
Simple workflow example demonstrating the workflow framework.

This example shows how to:
1. Create a workflow with configuration
2. Define custom tasks
3. Run the workflow with context
4. Handle results and errors
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

import yaml
import tempfile
from typing import Dict, Any

from src.framework.notebook import NotebookWorkflow, ConfigurableTask
from src.framework.core import TaskResult


class DataProcessingTask(ConfigurableTask):
    """Example task that processes data."""
    
    def execute(self, context: Dict[str, Any]) -> TaskResult:
        """Execute the data processing task."""
        # Get input data from context
        input_data = context.get('input_data', [])
        
        # Process the data (simple example)
        processed_data = []
        for item in input_data:
            processed_item = {
                'id': item.get('id'),
                'value': item.get('value', 0) * 2,  # Double the value
                'processed': True
            }
            processed_data.append(processed_item)
        
        self.logger.info(f"Processed {len(processed_data)} items")
        
        return TaskResult(
            success=True,
            data={
                'processed_data': processed_data,
                'count': len(processed_data)
            }
        )


class AnalysisTask(ConfigurableTask):
    """Example task that analyzes processed data."""
    
    def execute(self, context: Dict[str, Any]) -> TaskResult:
        """Execute the analysis task."""
        # Get processed data from context (from previous task)
        processed_data = context.get('processed_data', [])
        
        if not processed_data:
            return TaskResult(
                success=False,
                data={},
                error="No processed data available for analysis"
            )
        
        # Perform analysis
        total_value = sum(item.get('value', 0) for item in processed_data)
        avg_value = total_value / len(processed_data) if processed_data else 0
        
        analysis_result = {
            'total_value': total_value,
            'average_value': avg_value,
            'item_count': len(processed_data),
            'max_value': max((item.get('value', 0) for item in processed_data), default=0),
            'min_value': min((item.get('value', 0) for item in processed_data), default=0)
        }
        
        self.logger.info(f"Analysis completed: total={total_value}, avg={avg_value:.2f}")
        
        return TaskResult(
            success=True,
            data={
                'analysis': analysis_result
            }
        )


def create_example_config():
    """Create an example configuration."""
    config = {
        'workflow': {
            'name': 'data_processing_workflow',
            'parameters': {
                'input_data': [
                    {'id': 1, 'value': 10},
                    {'id': 2, 'value': 20},
                    {'id': 3, 'value': 30},
                    {'id': 4, 'value': 40}
                ]
            }
        },
        'tasks': [
            {
                'type': 'DataProcessingTask',
                'params': {
                    'name': 'process_data',
                    'input_data': '{{ input_data }}'
                }
            },
            {
                'type': 'AnalysisTask',
                'params': {
                    'name': 'analyze_data'
                }
            }
        ]
    }
    return config


def main():
    """Run the example workflow."""
    print("=== Simple Workflow Example ===\n")
    
    # Create configuration
    config = create_example_config()
    
    # Save config to temporary file
    with tempfile.NamedTemporaryFile(mode='w', suffix='.yaml', delete=False) as f:
        yaml.dump(config, f, default_flow_style=False)
        config_path = f.name
    
    try:
        # Create workflow
        workflow = NotebookWorkflow("data_processing_workflow", config_path)
        
        # Register custom tasks
        from src.tasks import TASK_REGISTRY
        TASK_REGISTRY['DataProcessingTask'] = DataProcessingTask
        TASK_REGISTRY['AnalysisTask'] = AnalysisTask
        
        # Define workflow (loads tasks from config)
        workflow.define()
        
        print(f"Workflow '{workflow.name}' created with {len(workflow.tasks)} tasks:")
        for task in workflow.tasks:
            print(f"  - {task.name} ({task.__class__.__name__})")
        
        print("\n=== Running Workflow ===\n")
        
        # Run the workflow
        results = workflow.run_with_config()
        
        print("=== Results ===\n")
        
        # Display results
        for task_name, result in results.items():
            print(f"Task: {task_name}")
            print(f"  Success: {result.success}")
            if result.success:
                print(f"  Data: {result.data}")
            else:
                print(f"  Error: {result.error}")
            print()
        
        # Show final context
        print("=== Final Context ===\n")
        for key, value in workflow.context.items():
            if isinstance(value, list) and len(value) > 3:
                print(f"{key}: {len(value)} items")
            else:
                print(f"{key}: {value}")
        
    finally:
        # Clean up
        os.unlink(config_path)


if __name__ == "__main__":
    main() 