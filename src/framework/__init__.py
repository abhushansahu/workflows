"""
Workflow Orchestrator Framework

An extensible, object-oriented Python framework for authoring, scheduling, 
and visualizing data-driven workflows via Jupyter notebooks.
"""

from .core import Workflow, Task, Scheduler
from .notebook import NotebookWorkflow
from .scheduler import CronJobScheduler
from .storage import VectorStore, SupabaseVectorStore
from .langgraph_extensions import AbstractNode, AbstractEdge

__version__ = "0.1.0"
__all__ = [
    "Workflow",
    "Task", 
    "Scheduler",
    "NotebookWorkflow",
    "CronJobScheduler",
    "VectorStore",
    "SupabaseVectorStore",
    "AbstractNode",
    "AbstractEdge",
] 