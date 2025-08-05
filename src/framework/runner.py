"""
Workflow runner module for command-line execution.

This module provides the main entry point for running workflows
from the command line with configuration files.
"""

import argparse
import sys
import logging
import yaml
from pathlib import Path
from typing import Dict, Any, Optional

from .notebook import NotebookWorkflow
from .scheduler import CronJobScheduler

logger = logging.getLogger(__name__)


def setup_logging(level: str = "INFO") -> None:
    """
    Set up logging configuration.
    
    Args:
        level: Log level
    """
    logging.basicConfig(
        level=getattr(logging, level.upper()),
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.StreamHandler(sys.stdout),
            logging.FileHandler('workflow.log')
        ]
    )


def load_config(config_path: str) -> Dict[str, Any]:
    """
    Load configuration from YAML file.
    
    Args:
        config_path: Path to configuration file
        
    Returns:
        Configuration data
    """
    try:
        with open(config_path, 'r') as f:
            config = yaml.safe_load(f)
        logger.info(f"Loaded configuration from {config_path}")
        return config
    except Exception as e:
        logger.error(f"Failed to load configuration from {config_path}: {e}")
        raise


def create_workflow(config: Dict[str, Any], workflow_name: str) -> NotebookWorkflow:
    """
    Create a workflow instance from configuration.
    
    Args:
        config: Configuration data
        workflow_name: Name of the workflow
        
    Returns:
        Workflow instance
    """
    try:
        workflow = NotebookWorkflow(name=workflow_name)
        workflow.config_data = config
        workflow.define()
        
        if not workflow.validate():
            raise ValueError("Workflow validation failed")
        
        logger.info(f"Created workflow: {workflow}")
        return workflow
        
    except Exception as e:
        logger.error(f"Failed to create workflow: {e}")
        raise


def run_workflow(workflow: NotebookWorkflow, context: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    """
    Run a workflow with optional context.
    
    Args:
        workflow: Workflow to run
        context: Optional context data
        
    Returns:
        Workflow results
    """
    try:
        logger.info(f"Starting workflow execution: {workflow.name}")
        
        if context is None:
            context = {}
        
        results = workflow.run(context)
        
        logger.info(f"Workflow execution completed: {workflow.name}")
        return results
        
    except Exception as e:
        logger.error(f"Workflow execution failed: {e}")
        raise


def register_workflow(workflow: NotebookWorkflow, config: Dict[str, Any]) -> bool:
    """
    Register a workflow with the scheduler.
    
    Args:
        workflow: Workflow to register
        config: Configuration data
        
    Returns:
        True if registration was successful
    """
    try:
        schedule = config.get('workflow', {}).get('schedule')
        if not schedule:
            logger.warning("No schedule specified in configuration")
            return False
        
        scheduler = CronJobScheduler()
        success = scheduler.register(workflow, schedule)
        
        if success:
            logger.info(f"Successfully registered workflow {workflow.name} with schedule {schedule}")
        else:
            logger.error(f"Failed to register workflow {workflow.name}")
        
        return success
        
    except Exception as e:
        logger.error(f"Failed to register workflow: {e}")
        return False


def list_scheduled_workflows() -> None:
    """
    List all scheduled workflows.
    """
    try:
        scheduler = CronJobScheduler()
        scheduled = scheduler.list_scheduled()
        
        if scheduled:
            print("\nScheduled Workflows:")
            print("-" * 50)
            for workflow in scheduled:
                print(f"Name: {workflow['name']}")
                print(f"Schedule: {workflow['schedule']}")
                print(f"Script: {workflow['script_path']}")
                if workflow.get('next_run'):
                    print(f"Next Run: {workflow['next_run']}")
                print()
        else:
            print("No scheduled workflows found.")
            
    except Exception as e:
        logger.error(f"Failed to list scheduled workflows: {e}")


def main():
    """
    Main entry point for the workflow runner.
    """
    parser = argparse.ArgumentParser(description="Workflow Orchestrator Runner")
    parser.add_argument("--config", "-c", required=True, help="Path to workflow configuration file")
    parser.add_argument("--workflow", "-w", help="Workflow name (defaults to config filename)")
    parser.add_argument("--run", action="store_true", help="Run the workflow immediately")
    parser.add_argument("--register", action="store_true", help="Register the workflow with scheduler")
    parser.add_argument("--list", action="store_true", help="List all scheduled workflows")
    parser.add_argument("--context", help="JSON string with context data")
    parser.add_argument("--log-level", default="INFO", help="Log level (DEBUG, INFO, WARNING, ERROR)")
    
    args = parser.parse_args()
    
    # Set up logging
    setup_logging(args.log_level)
    
    try:
        if args.list:
            list_scheduled_workflows()
            return
        
        # Load configuration
        config = load_config(args.config)
        
        # Determine workflow name
        workflow_name = args.workflow or Path(args.config).stem
        
        # Create workflow
        workflow = create_workflow(config, workflow_name)
        
        # Parse context if provided
        context = None
        if args.context:
            import json
            context = json.loads(args.context)
        
        # Run workflow if requested
        if args.run:
            results = run_workflow(workflow, context)
            print(f"\nWorkflow Results:")
            print(f"Workflow: {workflow.name}")
            print(f"Tasks executed: {len(results)}")
            
            for task_name, result in results.items():
                status = "SUCCESS" if result.success else "FAILED"
                print(f"  {task_name}: {status}")
                if not result.success and result.error:
                    print(f"    Error: {result.error}")
        
        # Register workflow if requested
        if args.register:
            success = register_workflow(workflow, config)
            if success:
                print(f"Workflow '{workflow.name}' registered successfully")
            else:
                print(f"Failed to register workflow '{workflow.name}'")
                sys.exit(1)
        
        # If neither run nor register specified, just validate
        if not args.run and not args.register:
            print(f"Workflow '{workflow.name}' validated successfully")
            print(f"Tasks: {len(workflow.tasks)}")
            for task in workflow.tasks:
                print(f"  - {task.name}")
    
    except Exception as e:
        logger.error(f"Workflow runner failed: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main() 