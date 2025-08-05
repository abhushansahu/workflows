"""
AI-related tasks for the workflow framework.

This module provides tasks for AI-powered analysis using OpenAI and other
AI services for intelligent data processing and insights generation.
"""

from typing import Dict, Any, List, Optional
import logging
from datetime import datetime
import json

from .base import BaseTask

logger = logging.getLogger(__name__)


class AIQueryTask(BaseTask):
    """
    Task for executing AI queries using OpenAI.
    
    This task sends prompts to AI models and processes the responses
    for intelligent data analysis and insights generation.
    """
    
    def __init__(self, model: str = "gpt-4", **kwargs):
        super().__init__(name=f"ai_query_{model}", **kwargs)
        self.model = model
        self.openai_client = None
    
    def _validate_config(self) -> None:
        """Validate task configuration."""
        if not self.model:
            raise ValueError("Model parameter is required")
    
    def _execute(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute the AI query task.
        
        Args:
            context: Workflow context
            
        Returns:
            Dict containing AI query results
        """
        self.log_progress(f"Executing AI query with model: {self.model}")
        
        # Initialize OpenAI client
        self._initialize_openai_client(context)
        
        # Prepare prompt
        prompt = self._prepare_prompt(context)
        
        # Execute AI query
        response = self._execute_ai_query(prompt, context)
        
        # Process response
        processed_response = self._process_response(response, context)
        
        self.log_progress("AI query completed successfully")
        
        return {
            'model': self.model,
            'prompt': prompt,
            'response': response,
            'processed_response': processed_response,
            'timestamp': datetime.now().isoformat()
        }
    
    def _initialize_openai_client(self, context: Dict[str, Any]) -> None:
        """
        Initialize the OpenAI client.
        
        Args:
            context: Workflow context
        """
        try:
            import openai
            
            # Get OpenAI API key from context or config
            api_key = self.get_context_value(context, 'openai_api_key') or self.get_param('openai_api_key')
            
            if not api_key:
                raise ValueError("OpenAI API key is required")
            
            self.openai_client = openai.OpenAI(api_key=api_key)
            self.log_progress("OpenAI client initialized")
            
        except ImportError:
            raise ImportError("openai package is required for AIQueryTask")
        except Exception as e:
            self.log_progress(f"Failed to initialize OpenAI client: {e}", level="error")
            raise
    
    def _prepare_prompt(self, context: Dict[str, Any]) -> str:
        """
        Prepare the prompt for the AI query.
        
        Args:
            context: Workflow context
            
        Returns:
            Formatted prompt
        """
        # Get prompt template from config or context
        prompt_template = self.get_param('prompt') or self.get_context_value(context, 'prompt')
        
        if not prompt_template:
            raise ValueError("Prompt template is required")
        
        # Perform template substitution
        prompt = prompt_template
        
        # Replace placeholders with context values
        for key, value in context.items():
            placeholder = f"{{{{{key}}}}}"
            if placeholder in prompt:
                if isinstance(value, (dict, list)):
                    prompt = prompt.replace(placeholder, json.dumps(value))
                else:
                    prompt = prompt.replace(placeholder, str(value))
        
        # Replace any remaining placeholders with empty strings
        import re
        prompt = re.sub(r'\{\{[^}]+\}\}', '', prompt)
        
        return prompt.strip()
    
    def _execute_ai_query(self, prompt: str, context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute the AI query using OpenAI.
        
        Args:
            prompt: The prompt to send to the AI model
            context: Workflow context
            
        Returns:
            AI response
        """
        try:
            # Get model parameters
            max_tokens = self.get_param('max_tokens', 1000)
            temperature = self.get_param('temperature', 0.7)
            
            # Execute the query
            response = self.openai_client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": self.get_param('system_prompt', "You are a helpful AI assistant.")},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=max_tokens,
                temperature=temperature
            )
            
            return {
                'content': response.choices[0].message.content,
                'usage': {
                    'prompt_tokens': response.usage.prompt_tokens,
                    'completion_tokens': response.usage.completion_tokens,
                    'total_tokens': response.usage.total_tokens
                },
                'model': response.model,
                'finish_reason': response.choices[0].finish_reason
            }
            
        except Exception as e:
            self.log_progress(f"AI query failed: {e}", level="error")
            raise
    
    def _process_response(self, response: Dict[str, Any], context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Process the AI response.
        
        Args:
            response: Raw AI response
            context: Workflow context
            
        Returns:
            Processed response
        """
        content = response.get('content', '')
        
        # Try to parse JSON if the response looks like JSON
        try:
            if content.strip().startswith('{') or content.strip().startswith('['):
                parsed_content = json.loads(content)
                return {
                    'type': 'json',
                    'data': parsed_content,
                    'raw_content': content
                }
        except json.JSONDecodeError:
            pass
        
        # Try to extract structured data using regex patterns
        structured_data = self._extract_structured_data(content)
        
        return {
            'type': 'text',
            'data': structured_data,
            'raw_content': content,
            'summary': content[:200] + "..." if len(content) > 200 else content
        }
    
    def _extract_structured_data(self, content: str) -> Dict[str, Any]:
        """
        Extract structured data from text content.
        
        Args:
            content: Text content from AI response
            
        Returns:
            Extracted structured data
        """
        import re
        
        structured_data = {}
        
        # Extract key-value pairs
        kv_pattern = r'(\w+):\s*([^\n]+)'
        matches = re.findall(kv_pattern, content)
        for key, value in matches:
            structured_data[key.strip()] = value.strip()
        
        # Extract lists
        list_pattern = r'(\w+):\s*\[([^\]]+)\]'
        list_matches = re.findall(list_pattern, content)
        for key, value in list_matches:
            items = [item.strip() for item in value.split(',')]
            structured_data[key.strip()] = items
        
        return structured_data


class AISummarizationTask(BaseTask):
    """
    Task for AI-powered text summarization.
    
    This task uses AI models to generate summaries of text content,
    useful for processing large amounts of data or generating insights.
    """
    
    def __init__(self, **kwargs):
        super().__init__(name="ai_summarization", **kwargs)
        self.openai_client = None
    
    def _execute(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute the AI summarization task.
        
        Args:
            context: Workflow context
            
        Returns:
            Dict containing summarization results
        """
        self.log_progress("Starting AI summarization task")
        
        # Initialize OpenAI client
        self._initialize_openai_client(context)
        
        # Get text to summarize
        text_to_summarize = self.require_context_value(context, 'text_to_summarize')
        
        # Generate summary
        summary = self._generate_summary(text_to_summarize, context)
        
        # Extract key points
        key_points = self._extract_key_points(text_to_summarize, context)
        
        self.log_progress("AI summarization completed successfully")
        
        return {
            'summary': summary,
            'key_points': key_points,
            'original_length': len(text_to_summarize),
            'summary_length': len(summary),
            'compression_ratio': len(summary) / len(text_to_summarize) if text_to_summarize else 0,
            'timestamp': datetime.now().isoformat()
        }
    
    def _initialize_openai_client(self, context: Dict[str, Any]) -> None:
        """
        Initialize the OpenAI client.
        
        Args:
            context: Workflow context
        """
        try:
            import openai
            
            api_key = self.get_context_value(context, 'openai_api_key') or self.get_param('openai_api_key')
            
            if not api_key:
                raise ValueError("OpenAI API key is required")
            
            self.openai_client = openai.OpenAI(api_key=api_key)
            self.log_progress("OpenAI client initialized")
            
        except ImportError:
            raise ImportError("openai package is required for AISummarizationTask")
        except Exception as e:
            self.log_progress(f"Failed to initialize OpenAI client: {e}", level="error")
            raise
    
    def _generate_summary(self, text: str, context: Dict[str, Any]) -> str:
        """
        Generate a summary of the given text.
        
        Args:
            text: Text to summarize
            context: Workflow context
            
        Returns:
            Generated summary
        """
        try:
            max_length = self.get_param('max_summary_length', 200)
            
            prompt = f"""
            Please provide a concise summary of the following text in {max_length} words or less:
            
            {text}
            
            Summary:
            """
            
            response = self.openai_client.chat.completions.create(
                model=self.get_param('model', 'gpt-4'),
                messages=[
                    {"role": "system", "content": "You are an expert at creating concise, accurate summaries."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=max_length * 2,  # Allow some extra tokens for formatting
                temperature=0.3  # Lower temperature for more consistent summaries
            )
            
            return response.choices[0].message.content.strip()
            
        except Exception as e:
            self.log_progress(f"Failed to generate summary: {e}", level="error")
            raise
    
    def _extract_key_points(self, text: str, context: Dict[str, Any]) -> List[str]:
        """
        Extract key points from the text.
        
        Args:
            text: Text to analyze
            context: Workflow context
            
        Returns:
            List of key points
        """
        try:
            max_points = self.get_param('max_key_points', 5)
            
            prompt = f"""
            Extract the {max_points} most important key points from the following text:
            
            {text}
            
            Key Points:
            """
            
            response = self.openai_client.chat.completions.create(
                model=self.get_param('model', 'gpt-4'),
                messages=[
                    {"role": "system", "content": "You are an expert at identifying key points and insights."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=500,
                temperature=0.3
            )
            
            content = response.choices[0].message.content.strip()
            
            # Parse key points from response
            key_points = []
            for line in content.split('\n'):
                line = line.strip()
                if line and not line.startswith('Key Points:'):
                    # Remove numbering if present
                    line = line.lstrip('0123456789.- ')
                    if line:
                        key_points.append(line)
            
            return key_points[:max_points]
            
        except Exception as e:
            self.log_progress(f"Failed to extract key points: {e}", level="error")
            return []


class AISentimentAnalysisTask(BaseTask):
    """
    Task for AI-powered sentiment analysis.
    
    This task uses AI models to analyze the sentiment of text content,
    useful for understanding customer feedback and social media monitoring.
    """
    
    def __init__(self, **kwargs):
        super().__init__(name="ai_sentiment_analysis", **kwargs)
        self.openai_client = None
    
    def _execute(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute the AI sentiment analysis task.
        
        Args:
            context: Workflow context
            
        Returns:
            Dict containing sentiment analysis results
        """
        self.log_progress("Starting AI sentiment analysis task")
        
        # Initialize OpenAI client
        self._initialize_openai_client(context)
        
        # Get text to analyze
        text_to_analyze = self.require_context_value(context, 'text_to_analyze')
        
        # Analyze sentiment
        sentiment_results = self._analyze_sentiment(text_to_analyze, context)
        
        self.log_progress("AI sentiment analysis completed successfully")
        
        return {
            'sentiment': sentiment_results,
            'text_length': len(text_to_analyze),
            'timestamp': datetime.now().isoformat()
        }
    
    def _initialize_openai_client(self, context: Dict[str, Any]) -> None:
        """
        Initialize the OpenAI client.
        
        Args:
            context: Workflow context
        """
        try:
            import openai
            
            api_key = self.get_context_value(context, 'openai_api_key') or self.get_param('openai_api_key')
            
            if not api_key:
                raise ValueError("OpenAI API key is required")
            
            self.openai_client = openai.OpenAI(api_key=api_key)
            self.log_progress("OpenAI client initialized")
            
        except ImportError:
            raise ImportError("openai package is required for AISentimentAnalysisTask")
        except Exception as e:
            self.log_progress(f"Failed to initialize OpenAI client: {e}", level="error")
            raise
    
    def _analyze_sentiment(self, text: str, context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Analyze the sentiment of the given text.
        
        Args:
            text: Text to analyze
            context: Workflow context
            
        Returns:
            Sentiment analysis results
        """
        try:
            prompt = f"""
            Analyze the sentiment of the following text and provide:
            1. Overall sentiment (positive, negative, neutral)
            2. Sentiment score (0-1, where 0 is very negative and 1 is very positive)
            3. Confidence level (0-1)
            4. Key emotional indicators
            5. Brief explanation
            
            Text: {text}
            
            Please respond in JSON format:
            {{
                "sentiment": "positive/negative/neutral",
                "score": 0.85,
                "confidence": 0.92,
                "emotional_indicators": ["joy", "satisfaction"],
                "explanation": "The text expresses positive emotions..."
            }}
            """
            
            response = self.openai_client.chat.completions.create(
                model=self.get_param('model', 'gpt-4'),
                messages=[
                    {"role": "system", "content": "You are an expert at sentiment analysis. Always respond with valid JSON."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=300,
                temperature=0.1  # Low temperature for consistent analysis
            )
            
            content = response.choices[0].message.content.strip()
            
            # Parse JSON response
            try:
                return json.loads(content)
            except json.JSONDecodeError:
                # Fallback if JSON parsing fails
                return {
                    "sentiment": "neutral",
                    "score": 0.5,
                    "confidence": 0.5,
                    "emotional_indicators": [],
                    "explanation": "Unable to parse sentiment analysis response",
                    "raw_response": content
                }
            
        except Exception as e:
            self.log_progress(f"Failed to analyze sentiment: {e}", level="error")
            raise 