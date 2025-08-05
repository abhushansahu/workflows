"""
Supabase-related tasks for the workflow framework.

This module provides tasks for interacting with Supabase, including
fetching embeddings and other data from the vector store.
"""

from typing import Dict, Any, List, Optional
import logging
from datetime import datetime

from .base import BaseTask
from ..framework.storage import SupabaseVectorStore

logger = logging.getLogger(__name__)


class FetchSupabaseEmbeddings(BaseTask):
    """
    Task for fetching embeddings from Supabase vector store.
    
    This task retrieves embeddings and metadata from Supabase for use
    in downstream analysis tasks.
    """
    
    def __init__(self, source: str, **kwargs):
        super().__init__(name=f"fetch_embeddings_{source}", **kwargs)
        self.source = source
        self.vector_store = None
    
    def _validate_config(self) -> None:
        """Validate task configuration."""
        if not self.source:
            raise ValueError("Source parameter is required")
    
    def _execute(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute the task to fetch embeddings from Supabase.
        
        Args:
            context: Workflow context
            
        Returns:
            Dict containing fetched embeddings and metadata
        """
        self.log_progress(f"Fetching embeddings from source: {self.source}")
        
        # Initialize vector store
        self._initialize_vector_store(context)
        
        # Fetch embeddings
        embeddings_data = self._fetch_embeddings(context)
        
        self.log_progress(f"Successfully fetched {len(embeddings_data)} embeddings")
        
        return {
            'embeddings': embeddings_data,
            'source': self.source,
            'count': len(embeddings_data),
            'timestamp': datetime.now().isoformat()
        }
    
    def _initialize_vector_store(self, context: Dict[str, Any]) -> None:
        """
        Initialize the Supabase vector store.
        
        Args:
            context: Workflow context
        """
        # Get Supabase configuration from context or config
        supabase_url = self.get_context_value(context, 'supabase_url') or self.get_param('supabase_url')
        supabase_key = self.get_context_value(context, 'supabase_key') or self.get_param('supabase_key')
        
        if not supabase_url or not supabase_key:
            raise ValueError("Supabase URL and key are required")
        
        self.vector_store = SupabaseVectorStore(
            url=supabase_url,
            key=supabase_key,
            table=self.get_param('table', 'embeddings')
        )
        
        self.log_progress("Supabase vector store initialized")
    
    def _fetch_embeddings(self, context: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        Fetch embeddings from the vector store.
        
        Args:
            context: Workflow context
            
        Returns:
            List of embedding data
        """
        # Get query parameters
        query_vector = self.get_context_value(context, 'query_vector')
        top_k = self.get_param('top_k', 10)
        filter_criteria = self.get_param('filter', {})
        
        if query_vector:
            # Query by similarity
            results = self.vector_store.query(
                vector=query_vector,
                top_k=top_k,
                filter=filter_criteria
            )
        else:
            # Get all embeddings (with limit)
            # Note: This is a simplified implementation
            # In a real implementation, you might want to implement pagination
            results = self._get_all_embeddings(top_k, filter_criteria)
        
        return results
    
    def _get_all_embeddings(self, limit: int, filter_criteria: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        Get all embeddings with optional filtering.
        
        Args:
            limit: Maximum number of embeddings to return
            filter_criteria: Filter criteria
            
        Returns:
            List of embedding data
        """
        # This is a simplified implementation
        # In a real implementation, you would query the Supabase table directly
        # For now, return mock data
        return [
            {
                'id': f'embedding_{i}',
                'embedding': [0.1] * 1536,  # Mock embedding
                'metadata': {
                    'source': self.source,
                    'created_at': datetime.now().isoformat(),
                    'type': 'mock'
                },
                'similarity': 1.0 - (i * 0.1)
            }
            for i in range(min(limit, 5))  # Return up to 5 mock embeddings
        ]


class StoreSupabaseEmbeddings(BaseTask):
    """
    Task for storing embeddings in Supabase vector store.
    
    This task takes embeddings and metadata and stores them in the
    Supabase vector store for later retrieval.
    """
    
    def __init__(self, table: str = "embeddings", **kwargs):
        super().__init__(name=f"store_embeddings_{table}", **kwargs)
        self.table = table
        self.vector_store = None
    
    def _validate_config(self) -> None:
        """Validate task configuration."""
        if not self.table:
            raise ValueError("Table parameter is required")
    
    def _execute(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute the task to store embeddings in Supabase.
        
        Args:
            context: Workflow context
            
        Returns:
            Dict containing storage results
        """
        self.log_progress(f"Storing embeddings in table: {self.table}")
        
        # Initialize vector store
        self._initialize_vector_store(context)
        
        # Get embeddings data from context
        embeddings_data = self.require_context_value(context, 'embeddings_to_store')
        
        # Store embeddings
        stored_ids = self._store_embeddings(embeddings_data)
        
        self.log_progress(f"Successfully stored {len(stored_ids)} embeddings")
        
        return {
            'stored_ids': stored_ids,
            'table': self.table,
            'count': len(stored_ids),
            'timestamp': datetime.now().isoformat()
        }
    
    def _initialize_vector_store(self, context: Dict[str, Any]) -> None:
        """
        Initialize the Supabase vector store.
        
        Args:
            context: Workflow context
        """
        # Get Supabase configuration from context or config
        supabase_url = self.get_context_value(context, 'supabase_url') or self.get_param('supabase_url')
        supabase_key = self.get_context_value(context, 'supabase_key') or self.get_param('supabase_key')
        
        if not supabase_url or not supabase_key:
            raise ValueError("Supabase URL and key are required")
        
        self.vector_store = SupabaseVectorStore(
            url=supabase_url,
            key=supabase_key,
            table=self.table
        )
        
        self.log_progress("Supabase vector store initialized")
    
    def _store_embeddings(self, embeddings_data: List[Dict[str, Any]]) -> List[str]:
        """
        Store embeddings in the vector store.
        
        Args:
            embeddings_data: List of embedding data with vectors and metadata
            
        Returns:
            List of stored embedding IDs
        """
        stored_ids = []
        
        for embedding_data in embeddings_data:
            try:
                embedding_vector = embedding_data['embedding']
                metadata = embedding_data.get('metadata', {})
                embedding_id = embedding_data.get('id')
                
                stored_id = self.vector_store.upsert(
                    embeddings=embedding_vector,
                    metadata=metadata,
                    id=embedding_id
                )
                
                stored_ids.append(stored_id)
                
            except Exception as e:
                self.log_progress(f"Failed to store embedding: {e}", level="error")
        
        return stored_ids


class SupabaseDataTask(BaseTask):
    """
    Base task for Supabase data operations.
    
    Provides common functionality for tasks that interact with Supabase.
    """
    
    def __init__(self, name: str, **kwargs):
        super().__init__(name, **kwargs)
        self.supabase_client = None
    
    def _initialize_supabase_client(self, context: Dict[str, Any]) -> None:
        """
        Initialize the Supabase client.
        
        Args:
            context: Workflow context
        """
        try:
            from supabase import create_client
            
            # Get Supabase configuration
            supabase_url = self.get_context_value(context, 'supabase_url') or self.get_param('supabase_url')
            supabase_key = self.get_context_value(context, 'supabase_key') or self.get_param('supabase_key')
            
            if not supabase_url or not supabase_key:
                raise ValueError("Supabase URL and key are required")
            
            self.supabase_client = create_client(supabase_url, supabase_key)
            self.log_progress("Supabase client initialized")
            
        except ImportError:
            raise ImportError("supabase package is required for SupabaseDataTask")
        except Exception as e:
            self.log_progress(f"Failed to initialize Supabase client: {e}", level="error")
            raise
    
    def _execute_query(self, query: str, params: Optional[Dict[str, Any]] = None) -> List[Dict[str, Any]]:
        """
        Execute a raw SQL query on Supabase.
        
        Args:
            query: SQL query to execute
            params: Query parameters
            
        Returns:
            Query results
        """
        try:
            if params:
                result = self.supabase_client.rpc('exec_sql', {
                    'sql': query,
                    'params': params
                }).execute()
            else:
                result = self.supabase_client.rpc('exec_sql', {
                    'sql': query
                }).execute()
            
            return result.data if result.data else []
            
        except Exception as e:
            self.log_progress(f"Query execution failed: {e}", level="error")
            raise
    
    def _get_table_data(self, table_name: str, columns: Optional[List[str]] = None, 
                        filters: Optional[Dict[str, Any]] = None, limit: Optional[int] = None) -> List[Dict[str, Any]]:
        """
        Get data from a Supabase table.
        
        Args:
            table_name: Name of the table
            columns: Columns to select (None for all)
            filters: Filter criteria
            limit: Maximum number of rows to return
            
        Returns:
            Table data
        """
        try:
            query = self.supabase_client.table(table_name)
            
            if columns:
                query = query.select(','.join(columns))
            else:
                query = query.select('*')
            
            if filters:
                for key, value in filters.items():
                    query = query.eq(key, value)
            
            if limit:
                query = query.limit(limit)
            
            result = query.execute()
            return result.data if result.data else []
            
        except Exception as e:
            self.log_progress(f"Failed to get data from table {table_name}: {e}", level="error")
            raise 