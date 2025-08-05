"""
LangGraph extensions for the workflow framework.

This module provides custom node and edge classes that extend LangGraph's
AbstractNode and AbstractEdge for marketing workflows.
"""

from abc import ABC, abstractmethod
from typing import Dict, Any, List, Optional, Union
import logging
from datetime import datetime

# Import LangGraph components
try:
    from langgraph import AbstractNode, AbstractEdge
except ImportError:
    # Fallback for when LangGraph is not available
    class AbstractNode(ABC):
        """Fallback AbstractNode for when LangGraph is not available."""
        pass
    
    class AbstractEdge(ABC):
        """Fallback AbstractEdge for when LangGraph is not available."""
        pass

logger = logging.getLogger(__name__)


class SparkTaskNode(AbstractNode):
    """
    Custom LangGraph node for Spark-based data processing tasks.
    
    This node can be used in LangGraph workflows for distributed data processing.
    """
    
    def __init__(self, task_name: str, spark_config: Dict[str, Any], **kwargs):
        super().__init__()
        self.task_name = task_name
        self.spark_config = spark_config
        self.config = kwargs
        self.logger = logging.getLogger(f"{__name__}.{self.__class__.__name__}")
    
    def process(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Process data using Spark.
        
        Args:
            data: Input data for processing
            
        Returns:
            Processed data
        """
        try:
            self.logger.info(f"Processing Spark task: {self.task_name}")
            
            # Simulate Spark processing
            # In a real implementation, you would initialize Spark and run jobs
            processed_data = self._execute_spark_job(data)
            
            self.logger.info(f"Spark task {self.task_name} completed successfully")
            return {
                'task_name': self.task_name,
                'status': 'completed',
                'data': processed_data,
                'timestamp': datetime.now().isoformat()
            }
            
        except Exception as e:
            self.logger.error(f"Spark task {self.task_name} failed: {e}")
            return {
                'task_name': self.task_name,
                'status': 'failed',
                'error': str(e),
                'timestamp': datetime.now().isoformat()
            }
    
    def _execute_spark_job(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute a Spark job with the given data.
        
        Args:
            data: Input data for the Spark job
            
        Returns:
            Processed data from Spark
        """
        # This is a simplified implementation
        # In a real implementation, you would:
        # 1. Initialize Spark session
        # 2. Load data into Spark DataFrames
        # 3. Apply transformations
        # 4. Collect results
        
        # For now, just return the input data with a marker
        return {
            'spark_processed': True,
            'original_data': data,
            'processing_time': datetime.now().isoformat()
        }


class EvaluatePerformanceNode(AbstractNode):
    """
    Custom LangGraph node for evaluating marketing performance metrics.
    
    This node analyzes performance data and generates insights.
    """
    
    def __init__(self, metrics: List[str], thresholds: Optional[Dict[str, float]] = None, **kwargs):
        super().__init__()
        self.metrics = metrics
        self.thresholds = thresholds or {}
        self.config = kwargs
        self.logger = logging.getLogger(f"{__name__}.{self.__class__.__name__}")
    
    def process(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Evaluate performance metrics.
        
        Args:
            data: Performance data to evaluate
            
        Returns:
            Evaluation results
        """
        try:
            self.logger.info(f"Evaluating performance metrics: {self.metrics}")
            
            evaluation_results = {}
            
            for metric in self.metrics:
                if metric in data:
                    value = data[metric]
                    threshold = self.thresholds.get(metric)
                    
                    evaluation_results[metric] = {
                        'value': value,
                        'threshold': threshold,
                        'status': self._evaluate_metric(value, threshold),
                        'insights': self._generate_insights(metric, value, threshold)
                    }
                else:
                    self.logger.warning(f"Metric {metric} not found in data")
                    evaluation_results[metric] = {
                        'value': None,
                        'threshold': self.thresholds.get(metric),
                        'status': 'missing',
                        'insights': f"Metric {metric} not available in data"
                    }
            
            self.logger.info(f"Performance evaluation completed for {len(evaluation_results)} metrics")
            return {
                'evaluation_results': evaluation_results,
                'timestamp': datetime.now().isoformat(),
                'metrics_evaluated': self.metrics
            }
            
        except Exception as e:
            self.logger.error(f"Performance evaluation failed: {e}")
            return {
                'status': 'failed',
                'error': str(e),
                'timestamp': datetime.now().isoformat()
            }
    
    def _evaluate_metric(self, value: float, threshold: Optional[float]) -> str:
        """
        Evaluate a single metric against its threshold.
        
        Args:
            value: Metric value
            threshold: Threshold value for comparison
            
        Returns:
            Evaluation status
        """
        if threshold is None:
            return 'no_threshold'
        
        if value >= threshold:
            return 'above_threshold'
        else:
            return 'below_threshold'
    
    def _generate_insights(self, metric: str, value: float, threshold: Optional[float]) -> str:
        """
        Generate insights for a metric.
        
        Args:
            metric: Metric name
            value: Metric value
            threshold: Threshold value
            
        Returns:
            Insight text
        """
        if threshold is None:
            return f"{metric}: {value} (no threshold set)"
        
        if value >= threshold:
            return f"{metric}: {value} (above threshold of {threshold})"
        else:
            return f"{metric}: {value} (below threshold of {threshold})"


class AIQueryNode(AbstractNode):
    """
    Custom LangGraph node for AI-powered queries.
    
    This node integrates with AI models for intelligent data analysis.
    """
    
    def __init__(self, model: str, prompt_template: str, **kwargs):
        super().__init__()
        self.model = model
        self.prompt_template = prompt_template
        self.config = kwargs
        self.logger = logging.getLogger(f"{__name__}.{self.__class__.__name__}")
    
    def process(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute an AI query.
        
        Args:
            data: Input data for the AI query
            
        Returns:
            AI query results
        """
        try:
            self.logger.info(f"Executing AI query with model: {self.model}")
            
            # Prepare prompt
            prompt = self._prepare_prompt(data)
            
            # Execute AI query
            response = self._execute_ai_query(prompt)
            
            self.logger.info(f"AI query completed successfully")
            return {
                'model': self.model,
                'prompt': prompt,
                'response': response,
                'timestamp': datetime.now().isoformat()
            }
            
        except Exception as e:
            self.logger.error(f"AI query failed: {e}")
            return {
                'model': self.model,
                'status': 'failed',
                'error': str(e),
                'timestamp': datetime.now().isoformat()
            }
    
    def _prepare_prompt(self, data: Dict[str, Any]) -> str:
        """
        Prepare the prompt for AI query.
        
        Args:
            data: Input data
            
        Returns:
            Formatted prompt
        """
        # Simple template substitution
        prompt = self.prompt_template
        
        for key, value in data.items():
            placeholder = f"{{{{{key}}}}}"
            if placeholder in prompt:
                prompt = prompt.replace(placeholder, str(value))
        
        return prompt
    
    def _execute_ai_query(self, prompt: str) -> str:
        """
        Execute the AI query.
        
        Args:
            prompt: The prompt to send to the AI model
            
        Returns:
            AI response
        """
        # This is a simplified implementation
        # In a real implementation, you would:
        # 1. Initialize OpenAI client
        # 2. Send prompt to the model
        # 3. Get response
        
        # For now, return a mock response
        return f"AI analysis for: {prompt[:100]}..."


class ConditionalEdge(AbstractEdge):
    """
    Custom LangGraph edge that routes based on conditions.
    
    This edge can be used to create conditional workflows in LangGraph.
    """
    
    def __init__(self, condition_func, **kwargs):
        super().__init__()
        self.condition_func = condition_func
        self.config = kwargs
        self.logger = logging.getLogger(f"{__name__}.{self.__class__.__name__}")
    
    def should_route(self, data: Dict[str, Any]) -> bool:
        """
        Determine if this edge should be taken based on the data.
        
        Args:
            data: Current workflow data
            
        Returns:
            bool: True if this edge should be taken
        """
        try:
            return self.condition_func(data)
        except Exception as e:
            self.logger.error(f"Error evaluating edge condition: {e}")
            return False


class NodeRegistry:
    """
    Registry for LangGraph nodes.
    
    This class provides a central registry for all custom nodes,
    making them available for dynamic workflow construction.
    """
    
    def __init__(self):
        self.nodes: Dict[str, type] = {}
        self.logger = logging.getLogger(f"{__name__}.{self.__class__.__name__}")
    
    def register(self, name: str, node_class: type) -> None:
        """
        Register a node class.
        
        Args:
            name: Name for the node
            node_class: Node class to register
        """
        if not issubclass(node_class, AbstractNode):
            raise ValueError(f"Node class must inherit from AbstractNode")
        
        self.nodes[name] = node_class
        self.logger.info(f"Registered node: {name} -> {node_class.__name__}")
    
    def get(self, name: str) -> Optional[type]:
        """
        Get a node class by name.
        
        Args:
            name: Name of the node
            
        Returns:
            Node class or None if not found
        """
        return self.nodes.get(name)
    
    def list(self) -> List[str]:
        """
        List all registered node names.
        
        Returns:
            List of registered node names
        """
        return list(self.nodes.keys())
    
    def create(self, name: str, **kwargs) -> AbstractNode:
        """
        Create a node instance by name.
        
        Args:
            name: Name of the node to create
            **kwargs: Arguments for node constructor
            
        Returns:
            Node instance
            
        Raises:
            ValueError: If node name is not registered
        """
        node_class = self.get(name)
        if node_class is None:
            raise ValueError(f"Unknown node type: {name}")
        
        return node_class(**kwargs)


# Global node registry
NODE_REGISTRY = NodeRegistry()

# Register default nodes
NODE_REGISTRY.register('spark_task', SparkTaskNode)
NODE_REGISTRY.register('evaluate_performance', EvaluatePerformanceNode)
NODE_REGISTRY.register('ai_query', AIQueryNode) 