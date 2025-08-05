"""
Task implementations for the workflow framework.

This module provides concrete task implementations that can be used
in workflows for various data processing and analysis operations.
"""

from .base import ConfigurableTask
from .supabase_tasks import FetchSupabaseEmbeddings
from .ai_tasks import AIQueryTask
from .evaluation_tasks import EvaluatePerformance
from .marketing_tasks import MarketingAnalysisTask

# Task registry for dynamic loading
TASK_REGISTRY = {
    'FetchSupabaseEmbeddings': FetchSupabaseEmbeddings,
    'AIQueryTask': AIQueryTask,
    'EvaluatePerformance': EvaluatePerformance,
    'MarketingAnalysisTask': MarketingAnalysisTask,
}

__all__ = [
    'ConfigurableTask',
    'FetchSupabaseEmbeddings',
    'AIQueryTask', 
    'EvaluatePerformance',
    'MarketingAnalysisTask',
    'TASK_REGISTRY',
] 