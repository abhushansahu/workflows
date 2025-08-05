"""
Cron job scheduler implementation for workflow orchestration.

This module provides the CronJobScheduler class that integrates with the system cron
to schedule workflow executions.
"""

import os
import subprocess
import tempfile
from typing import Dict, Any, List, Optional
from pathlib import Path
import logging
from croniter import croniter
from datetime import datetime

from .core import Scheduler, Workflow

logger = logging.getLogger(__name__)


class CronJobScheduler(Scheduler):
    """
    Scheduler implementation using system cron.
    
    Registers workflows with the system cron daemon for automated execution.
    """
    
    def __init__(self, script_dir: Optional[str] = None):
        super().__init__()
        self.script_dir = script_dir or os.path.expanduser("~/.workflow_scripts")
        self._ensure_script_dir()
    
    def _ensure_script_dir(self) -> None:
        """Ensure the script directory exists."""
        Path(self.script_dir).mkdir(parents=True, exist_ok=True)
    
    def register(self, workflow: Workflow, schedule: str) -> bool:
        """
        Register a workflow with the cron scheduler.
        
        Args:
            workflow: The workflow to register
            schedule: Cron expression (e.g., "0 2 * * *")
            
        Returns:
            bool: True if registration was successful
        """
        try:
            # Validate cron expression
            if not self._validate_cron_expression(schedule):
                self.logger.error(f"Invalid cron expression: {schedule}")
                return False
            
            # Create shell script for the workflow
            script_path = self._create_workflow_script(workflow)
            
            # Add to crontab
            cron_entry = self._create_cron_entry(schedule, script_path)
            self._add_to_crontab(cron_entry)
            
            # Store workflow reference
            self.workflows[workflow.name] = workflow
            
            self.logger.info(f"Registered workflow '{workflow.name}' with schedule '{schedule}'")
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to register workflow '{workflow.name}': {e}")
            return False
    
    def unregister(self, workflow_name: str) -> bool:
        """
        Unregister a workflow from the cron scheduler.
        
        Args:
            workflow_name: Name of the workflow to unregister
            
        Returns:
            bool: True if unregistration was successful
        """
        try:
            # Remove from crontab
            self._remove_from_crontab(workflow_name)
            
            # Remove script file
            script_path = os.path.join(self.script_dir, f"{workflow_name}.sh")
            if os.path.exists(script_path):
                os.remove(script_path)
            
            # Remove from workflows dict
            if workflow_name in self.workflows:
                del self.workflows[workflow_name]
            
            self.logger.info(f"Unregistered workflow '{workflow_name}'")
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to unregister workflow '{workflow_name}': {e}")
            return False
    
    def list_scheduled(self) -> List[Dict[str, Any]]:
        """
        List all scheduled workflows.
        
        Returns:
            List of scheduled workflow information
        """
        try:
            # Get current crontab
            crontab_output = subprocess.check_output(
                ["crontab", "-l"], 
                stderr=subprocess.PIPE,
                text=True
            )
            
            scheduled = []
            for line in crontab_output.splitlines():
                if line.strip() and not line.startswith('#'):
                    parts = line.split()
                    if len(parts) >= 6:
                        schedule = ' '.join(parts[:5])
                        script_path = parts[5]
                        
                        # Extract workflow name from script path
                        workflow_name = os.path.basename(script_path).replace('.sh', '')
                        
                        scheduled.append({
                            'name': workflow_name,
                            'schedule': schedule,
                            'script_path': script_path,
                            'next_run': self._get_next_run(schedule)
                        })
            
            return scheduled
            
        except subprocess.CalledProcessError:
            # No crontab exists
            return []
        except Exception as e:
            self.logger.error(f"Failed to list scheduled workflows: {e}")
            return []
    
    def _validate_cron_expression(self, schedule: str) -> bool:
        """
        Validate a cron expression.
        
        Args:
            schedule: Cron expression to validate
            
        Returns:
            bool: True if expression is valid
        """
        try:
            croniter(schedule)
            return True
        except Exception:
            return False
    
    def _create_workflow_script(self, workflow: Workflow) -> str:
        """
        Create a shell script to execute the workflow.
        
        Args:
            workflow: The workflow to create a script for
            
        Returns:
            str: Path to the created script
        """
        script_path = os.path.join(self.script_dir, f"{workflow.name}.sh")
        
        # Get Python executable and project path
        python_exe = os.sys.executable
        project_root = self._get_project_root()
        
        script_content = f"""#!/bin/bash
# Auto-generated script for workflow: {workflow.name}
# Generated on: {datetime.now().isoformat()}

# Set up environment
export PYTHONPATH="{project_root}:$PYTHONPATH"

# Activate virtual environment if it exists
if [ -f "{project_root}/venv/bin/activate" ]; then
    source "{project_root}/venv/bin/activate"
fi

# Run the workflow
cd "{project_root}"
{python_exe} -m framework.runner --workflow {workflow.name} --config {workflow.config_path or 'None'}

# Log completion
echo "$(date): Workflow {workflow.name} completed" >> /tmp/workflow.log
"""
        
        with open(script_path, 'w') as f:
            f.write(script_content)
        
        # Make script executable
        os.chmod(script_path, 0o755)
        
        return script_path
    
    def _create_cron_entry(self, schedule: str, script_path: str) -> str:
        """
        Create a cron entry for the workflow.
        
        Args:
            schedule: Cron expression
            script_path: Path to the workflow script
            
        Returns:
            str: Cron entry line
        """
        return f"{schedule} {script_path} >> /tmp/workflow_{os.path.basename(script_path).replace('.sh', '')}.log 2>&1"
    
    def _add_to_crontab(self, cron_entry: str) -> None:
        """
        Add a cron entry to the current user's crontab.
        
        Args:
            cron_entry: The cron entry to add
        """
        try:
            # Get current crontab
            result = subprocess.run(
                ["crontab", "-l"],
                capture_output=True,
                text=True
            )
            
            current_crontab = result.stdout if result.returncode == 0 else ""
            
            # Add new entry if it doesn't exist
            if cron_entry not in current_crontab:
                new_crontab = current_crontab.rstrip() + "\n" + cron_entry + "\n"
                
                # Write new crontab
                with tempfile.NamedTemporaryFile(mode='w', delete=False) as f:
                    f.write(new_crontab)
                    temp_file = f.name
                
                subprocess.run(["crontab", temp_file], check=True)
                os.unlink(temp_file)
                
        except subprocess.CalledProcessError as e:
            raise Exception(f"Failed to update crontab: {e}")
    
    def _remove_from_crontab(self, workflow_name: str) -> None:
        """
        Remove cron entries for a specific workflow.
        
        Args:
            workflow_name: Name of the workflow to remove
        """
        try:
            # Get current crontab
            result = subprocess.run(
                ["crontab", "-l"],
                capture_output=True,
                text=True
            )
            
            if result.returncode != 0:
                return  # No crontab exists
            
            current_crontab = result.stdout
            script_path = os.path.join(self.script_dir, f"{workflow_name}.sh")
            
            # Remove lines containing the script path
            new_lines = []
            for line in current_crontab.splitlines():
                if script_path not in line:
                    new_lines.append(line)
            
            new_crontab = "\n".join(new_lines) + "\n"
            
            # Write updated crontab
            with tempfile.NamedTemporaryFile(mode='w', delete=False) as f:
                f.write(new_crontab)
                temp_file = f.name
            
            subprocess.run(["crontab", temp_file], check=True)
            os.unlink(temp_file)
            
        except subprocess.CalledProcessError as e:
            raise Exception(f"Failed to update crontab: {e}")
    
    def _get_next_run(self, schedule: str) -> Optional[datetime]:
        """
        Get the next run time for a cron schedule.
        
        Args:
            schedule: Cron expression
            
        Returns:
            datetime: Next run time, or None if invalid
        """
        try:
            cron = croniter(schedule, datetime.now())
            return cron.get_next(datetime)
        except Exception:
            return None
    
    def _get_project_root(self) -> str:
        """
        Get the project root directory.
        
        Returns:
            str: Project root path
        """
        # This is a simplified implementation
        # In a real implementation, you might want to detect this more robustly
        current_dir = os.getcwd()
        
        # Look for common project indicators
        for root, dirs, files in os.walk(current_dir):
            if 'pyproject.toml' in files or 'setup.py' in files:
                return root
        
        return current_dir
    
    @classmethod
    def register_workflow(cls, workflow: Workflow, cron: str) -> bool:
        """
        Class method to register a workflow with cron scheduling.
        
        Args:
            workflow: The workflow to register
            cron: Cron expression
            
        Returns:
            bool: True if registration was successful
        """
        scheduler = cls()
        return scheduler.register(workflow, cron) 