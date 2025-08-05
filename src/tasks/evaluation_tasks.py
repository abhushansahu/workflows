"""
Evaluation tasks for the workflow framework.

This module provides tasks for evaluating performance metrics,
generating insights, and creating visualizations for data analysis.
"""

from typing import Dict, Any, List, Optional, Union
import logging
from datetime import datetime
import json
import statistics

from .base import BaseTask

logger = logging.getLogger(__name__)


class EvaluatePerformance(BaseTask):
    """
    Task for evaluating performance metrics.
    
    This task analyzes performance data and generates insights
    based on predefined metrics and thresholds.
    """
    
    def __init__(self, metrics: List[str], **kwargs):
        super().__init__(name="evaluate_performance", **kwargs)
        self.metrics = metrics
        self.thresholds = self.get_param('thresholds', {})
    
    def _validate_config(self) -> None:
        """Validate task configuration."""
        if not self.metrics:
            raise ValueError("At least one metric must be specified")
    
    def _execute(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute the performance evaluation task.
        
        Args:
            context: Workflow context
            
        Returns:
            Dict containing evaluation results
        """
        self.log_progress(f"Evaluating performance metrics: {self.metrics}")
        
        # Get performance data from context
        performance_data = self.get_context_value(context, 'performance_data', {})
        
        # Evaluate each metric
        evaluation_results = {}
        insights = []
        
        for metric in self.metrics:
            metric_result = self._evaluate_metric(metric, performance_data, context)
            evaluation_results[metric] = metric_result
            
            if metric_result.get('insight'):
                insights.append(metric_result['insight'])
        
        # Generate overall assessment
        overall_assessment = self._generate_overall_assessment(evaluation_results)
        
        # Create visualizations if requested
        visualizations = self._create_visualizations(evaluation_results, context)
        
        self.log_progress(f"Performance evaluation completed for {len(self.metrics)} metrics")
        
        return {
            'evaluation_results': evaluation_results,
            'overall_assessment': overall_assessment,
            'insights': insights,
            'visualizations': visualizations,
            'metrics_evaluated': self.metrics,
            'timestamp': datetime.now().isoformat()
        }
    
    def _evaluate_metric(self, metric: str, data: Dict[str, Any], context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Evaluate a single performance metric.
        
        Args:
            metric: Metric name
            data: Performance data
            context: Workflow context
            
        Returns:
            Metric evaluation result
        """
        value = data.get(metric)
        threshold = self.thresholds.get(metric)
        
        if value is None:
            return {
                'value': None,
                'threshold': threshold,
                'status': 'missing',
                'insight': f"Metric {metric} not available in data"
            }
        
        # Determine status based on threshold
        status = self._determine_status(value, threshold)
        
        # Generate insight
        insight = self._generate_metric_insight(metric, value, threshold, status)
        
        # Calculate trend if historical data is available
        trend = self._calculate_trend(metric, data, context)
        
        return {
            'value': value,
            'threshold': threshold,
            'status': status,
            'insight': insight,
            'trend': trend,
            'timestamp': datetime.now().isoformat()
        }
    
    def _determine_status(self, value: float, threshold: Optional[float]) -> str:
        """
        Determine the status of a metric based on its value and threshold.
        
        Args:
            value: Metric value
            threshold: Threshold value
            
        Returns:
            Status string
        """
        if threshold is None:
            return 'no_threshold'
        
        if value >= threshold:
            return 'above_threshold'
        else:
            return 'below_threshold'
    
    def _generate_metric_insight(self, metric: str, value: float, threshold: Optional[float], status: str) -> str:
        """
        Generate an insight for a metric.
        
        Args:
            metric: Metric name
            value: Metric value
            threshold: Threshold value
            status: Metric status
            
        Returns:
            Insight text
        """
        if status == 'missing':
            return f"Metric {metric} is not available in the data"
        
        if status == 'no_threshold':
            return f"{metric}: {value} (no threshold set for comparison)"
        
        if status == 'above_threshold':
            return f"{metric}: {value} (above threshold of {threshold}) - performing well"
        else:
            return f"{metric}: {value} (below threshold of {threshold}) - needs attention"
    
    def _calculate_trend(self, metric: str, data: Dict[str, Any], context: Dict[str, Any]) -> Optional[str]:
        """
        Calculate trend for a metric if historical data is available.
        
        Args:
            metric: Metric name
            data: Current performance data
            context: Workflow context
            
        Returns:
            Trend description or None
        """
        historical_data = self.get_context_value(context, 'historical_data', {})
        
        if metric in historical_data and len(historical_data[metric]) > 1:
            values = historical_data[metric]
            if len(values) >= 2:
                current = values[-1]
                previous = values[-2]
                
                if current > previous:
                    return 'increasing'
                elif current < previous:
                    return 'decreasing'
                else:
                    return 'stable'
        
        return None
    
    def _generate_overall_assessment(self, evaluation_results: Dict[str, Any]) -> Dict[str, Any]:
        """
        Generate an overall assessment of all metrics.
        
        Args:
            evaluation_results: Results of individual metric evaluations
            
        Returns:
            Overall assessment
        """
        total_metrics = len(evaluation_results)
        above_threshold = sum(1 for r in evaluation_results.values() if r.get('status') == 'above_threshold')
        below_threshold = sum(1 for r in evaluation_results.values() if r.get('status') == 'below_threshold')
        missing = sum(1 for r in evaluation_results.values() if r.get('status') == 'missing')
        
        success_rate = above_threshold / total_metrics if total_metrics > 0 else 0
        
        if success_rate >= 0.8:
            overall_status = 'excellent'
        elif success_rate >= 0.6:
            overall_status = 'good'
        elif success_rate >= 0.4:
            overall_status = 'fair'
        else:
            overall_status = 'poor'
        
        return {
            'overall_status': overall_status,
            'success_rate': success_rate,
            'metrics_above_threshold': above_threshold,
            'metrics_below_threshold': below_threshold,
            'missing_metrics': missing,
            'total_metrics': total_metrics
        }
    
    def _create_visualizations(self, evaluation_results: Dict[str, Any], context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Create visualizations for the evaluation results.
        
        Args:
            evaluation_results: Evaluation results
            context: Workflow context
            
        Returns:
            Visualization data
        """
        # This is a simplified implementation
        # In a real implementation, you would create actual charts/graphs
        
        visualization_data = {
            'metric_values': {},
            'status_distribution': {},
            'trend_data': {}
        }
        
        for metric, result in evaluation_results.items():
            visualization_data['metric_values'][metric] = result.get('value')
            visualization_data['status_distribution'][metric] = result.get('status')
            visualization_data['trend_data'][metric] = result.get('trend')
        
        return visualization_data


class DataQualityTask(BaseTask):
    """
    Task for evaluating data quality metrics.
    
    This task analyzes data quality indicators such as completeness,
    accuracy, consistency, and timeliness.
    """
    
    def __init__(self, **kwargs):
        super().__init__(name="data_quality_evaluation", **kwargs)
        self.quality_metrics = self.get_param('quality_metrics', [
            'completeness', 'accuracy', 'consistency', 'timeliness'
        ])
    
    def _execute(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute the data quality evaluation task.
        
        Args:
            context: Workflow context
            
        Returns:
            Dict containing data quality results
        """
        self.log_progress("Starting data quality evaluation")
        
        # Get data from context
        data = self.get_context_value(context, 'data_to_evaluate', [])
        
        if not data:
            self.log_progress("No data provided for quality evaluation", level="warning")
            return {
                'quality_score': 0.0,
                'issues': ['No data provided for evaluation'],
                'timestamp': datetime.now().isoformat()
            }
        
        # Evaluate each quality metric
        quality_results = {}
        
        for metric in self.quality_metrics:
            quality_results[metric] = self._evaluate_quality_metric(metric, data, context)
        
        # Calculate overall quality score
        overall_score = self._calculate_overall_quality_score(quality_results)
        
        # Identify issues
        issues = self._identify_quality_issues(quality_results)
        
        self.log_progress(f"Data quality evaluation completed. Overall score: {overall_score:.2f}")
        
        return {
            'quality_results': quality_results,
            'overall_score': overall_score,
            'issues': issues,
            'timestamp': datetime.now().isoformat()
        }
    
    def _evaluate_quality_metric(self, metric: str, data: List[Dict[str, Any]], context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Evaluate a specific data quality metric.
        
        Args:
            metric: Quality metric name
            data: Data to evaluate
            context: Workflow context
            
        Returns:
            Quality metric evaluation result
        """
        if metric == 'completeness':
            return self._evaluate_completeness(data)
        elif metric == 'accuracy':
            return self._evaluate_accuracy(data)
        elif metric == 'consistency':
            return self._evaluate_consistency(data)
        elif metric == 'timeliness':
            return self._evaluate_timeliness(data, context)
        else:
            return {
                'score': 0.0,
                'issues': [f'Unknown quality metric: {metric}'],
                'details': {}
            }
    
    def _evaluate_completeness(self, data: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Evaluate data completeness.
        
        Args:
            data: Data to evaluate
            
        Returns:
            Completeness evaluation result
        """
        if not data:
            return {'score': 0.0, 'issues': ['No data provided'], 'details': {}}
        
        total_fields = 0
        missing_fields = 0
        
        for record in data:
            for value in record.values():
                total_fields += 1
                if value is None or value == '':
                    missing_fields += 1
        
        completeness_score = 1.0 - (missing_fields / total_fields) if total_fields > 0 else 0.0
        
        issues = []
        if completeness_score < 0.9:
            issues.append(f"Data completeness is {completeness_score:.2%} - missing {missing_fields} fields")
        
        return {
            'score': completeness_score,
            'issues': issues,
            'details': {
                'total_fields': total_fields,
                'missing_fields': missing_fields,
                'completeness_percentage': completeness_score * 100
            }
        }
    
    def _evaluate_accuracy(self, data: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Evaluate data accuracy.
        
        Args:
            data: Data to evaluate
            
        Returns:
            Accuracy evaluation result
        """
        # This is a simplified implementation
        # In a real implementation, you would have specific accuracy rules
        
        accuracy_score = 0.95  # Mock score
        issues = []
        
        if accuracy_score < 0.9:
            issues.append("Data accuracy below threshold")
        
        return {
            'score': accuracy_score,
            'issues': issues,
            'details': {
                'accuracy_percentage': accuracy_score * 100
            }
        }
    
    def _evaluate_consistency(self, data: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Evaluate data consistency.
        
        Args:
            data: Data to evaluate
            
        Returns:
            Consistency evaluation result
        """
        if not data:
            return {'score': 0.0, 'issues': ['No data provided'], 'details': {}}
        
        # Check for consistent data types and formats
        consistency_issues = 0
        total_checks = 0
        
        for record in data:
            for key, value in record.items():
                total_checks += 1
                # Simple consistency check - in real implementation, you'd have specific rules
                if isinstance(value, str) and len(value) > 1000:  # Suspiciously long string
                    consistency_issues += 1
        
        consistency_score = 1.0 - (consistency_issues / total_checks) if total_checks > 0 else 0.0
        
        issues = []
        if consistency_score < 0.9:
            issues.append(f"Data consistency issues detected: {consistency_issues} problems")
        
        return {
            'score': consistency_score,
            'issues': issues,
            'details': {
                'total_checks': total_checks,
                'consistency_issues': consistency_issues,
                'consistency_percentage': consistency_score * 100
            }
        }
    
    def _evaluate_timeliness(self, data: List[Dict[str, Any]], context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Evaluate data timeliness.
        
        Args:
            data: Data to evaluate
            context: Workflow context
            
        Returns:
            Timeliness evaluation result
        """
        # This is a simplified implementation
        # In a real implementation, you would check actual timestamps
        
        timeliness_score = 0.98  # Mock score
        issues = []
        
        if timeliness_score < 0.9:
            issues.append("Data timeliness below threshold")
        
        return {
            'score': timeliness_score,
            'issues': issues,
            'details': {
                'timeliness_percentage': timeliness_score * 100
            }
        }
    
    def _calculate_overall_quality_score(self, quality_results: Dict[str, Any]) -> float:
        """
        Calculate overall data quality score.
        
        Args:
            quality_results: Individual quality metric results
            
        Returns:
            Overall quality score
        """
        if not quality_results:
            return 0.0
        
        scores = [result.get('score', 0.0) for result in quality_results.values()]
        return statistics.mean(scores)
    
    def _identify_quality_issues(self, quality_results: Dict[str, Any]) -> List[str]:
        """
        Identify quality issues from evaluation results.
        
        Args:
            quality_results: Quality evaluation results
            
        Returns:
            List of quality issues
        """
        issues = []
        
        for metric, result in quality_results.items():
            if result.get('score', 0.0) < 0.9:
                issues.append(f"{metric}: {result.get('score', 0.0):.2%} score")
            
            issues.extend(result.get('issues', []))
        
        return issues 