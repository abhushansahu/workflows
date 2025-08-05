"""
Vector store implementations for the workflow framework.

This module provides abstract vector store interfaces and concrete implementations
for Supabase integration.
"""

from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional, Tuple
import logging

logger = logging.getLogger(__name__)


class VectorStore(ABC):
    """
    Abstract base class for vector stores.
    
    Follows Dependency Inversion Principle - high-level modules depend on this abstraction.
    """
    
    def __init__(self, **kwargs):
        self.config = kwargs
        self.logger = logging.getLogger(f"{__name__}.{self.__class__.__name__}")
    
    @abstractmethod
    def upsert(self, embeddings: List[float], metadata: Dict[str, Any], id: Optional[str] = None) -> str:
        """
        Insert or update embeddings in the vector store.
        
        Args:
            embeddings: Vector embeddings to store
            metadata: Associated metadata
            id: Optional ID for the embedding
            
        Returns:
            str: ID of the stored embedding
        """
        pass
    
    @abstractmethod
    def query(self, vector: List[float], top_k: int = 10, filter: Optional[Dict[str, Any]] = None) -> List[Dict[str, Any]]:
        """
        Query the vector store for similar embeddings.
        
        Args:
            vector: Query vector
            top_k: Number of results to return
            filter: Optional filter criteria
            
        Returns:
            List of results with embeddings and metadata
        """
        pass
    
    @abstractmethod
    def delete(self, id: str) -> bool:
        """
        Delete an embedding from the vector store.
        
        Args:
            id: ID of the embedding to delete
            
        Returns:
            bool: True if deletion was successful
        """
        pass
    
    @abstractmethod
    def list_collections(self) -> List[str]:
        """
        List available collections/tables.
        
        Returns:
            List of collection names
        """
        pass


class SupabaseVectorStore(VectorStore):
    """
    Supabase vector store implementation.
    
    Uses Supabase's vector extension for embedding storage and retrieval.
    """
    
    def __init__(self, url: str, key: str, **kwargs):
        super().__init__(**kwargs)
        self.url = url
        self.key = key
        self.client = None
        self._initialize_client()
    
    def _initialize_client(self) -> None:
        """Initialize the Supabase client."""
        try:
            from supabase import create_client
            self.client = create_client(self.url, self.key)
            self.logger.info("Supabase client initialized successfully")
        except ImportError:
            raise ImportError("supabase package is required for SupabaseVectorStore")
        except Exception as e:
            self.logger.error(f"Failed to initialize Supabase client: {e}")
            raise
    
    def upsert(self, embeddings: List[float], metadata: Dict[str, Any], id: Optional[str] = None) -> str:
        """
        Insert or update embeddings in Supabase.
        
        Args:
            embeddings: Vector embeddings to store
            metadata: Associated metadata
            id: Optional ID for the embedding
            
        Returns:
            str: ID of the stored embedding
        """
        try:
            table_name = self.config.get('table', 'embeddings')
            
            # Prepare data for insertion
            data = {
                'embedding': embeddings,
                'metadata': metadata
            }
            
            if id:
                data['id'] = id
            
            # Insert into Supabase
            result = self.client.table(table_name).upsert(data).execute()
            
            if result.data:
                stored_id = result.data[0].get('id', id)
                self.logger.info(f"Successfully upserted embedding with ID: {stored_id}")
                return str(stored_id)
            else:
                raise Exception("No data returned from upsert operation")
                
        except Exception as e:
            self.logger.error(f"Failed to upsert embedding: {e}")
            raise
    
    def query(self, vector: List[float], top_k: int = 10, filter: Optional[Dict[str, Any]] = None) -> List[Dict[str, Any]]:
        """
        Query Supabase for similar embeddings.
        
        Args:
            vector: Query vector
            top_k: Number of results to return
            filter: Optional filter criteria
            
        Returns:
            List of results with embeddings and metadata
        """
        try:
            table_name = self.config.get('table', 'embeddings')
            
            # Build query
            query = self.client.table(table_name).select('*')
            
            # Add filter if provided
            if filter:
                for key, value in filter.items():
                    query = query.eq(key, value)
            
            # Add vector similarity search
            # Note: This assumes you have the pgvector extension installed
            # and a similarity function available
            query = query.order(f"embedding <-> '{vector}'::vector")
            query = query.limit(top_k)
            
            result = query.execute()
            
            if result.data:
                return [
                    {
                        'id': item.get('id'),
                        'embedding': item.get('embedding'),
                        'metadata': item.get('metadata'),
                        'similarity': item.get('similarity', 0.0)
                    }
                    for item in result.data
                ]
            else:
                return []
                
        except Exception as e:
            self.logger.error(f"Failed to query embeddings: {e}")
            raise
    
    def delete(self, id: str) -> bool:
        """
        Delete an embedding from Supabase.
        
        Args:
            id: ID of the embedding to delete
            
        Returns:
            bool: True if deletion was successful
        """
        try:
            table_name = self.config.get('table', 'embeddings')
            
            result = self.client.table(table_name).delete().eq('id', id).execute()
            
            if result.data:
                self.logger.info(f"Successfully deleted embedding with ID: {id}")
                return True
            else:
                self.logger.warning(f"No embedding found with ID: {id}")
                return False
                
        except Exception as e:
            self.logger.error(f"Failed to delete embedding {id}: {e}")
            return False
    
    def list_collections(self) -> List[str]:
        """
        List available tables in Supabase.
        
        Returns:
            List of table names
        """
        try:
            # This is a simplified implementation
            # In a real implementation, you might want to query the information schema
            return ['embeddings']  # Default table
        except Exception as e:
            self.logger.error(f"Failed to list collections: {e}")
            return []
    
    def create_table(self, table_name: str, dimension: int = 1536) -> bool:
        """
        Create a new embeddings table in Supabase.
        
        Args:
            table_name: Name of the table to create
            dimension: Dimension of the embeddings
            
        Returns:
            bool: True if table creation was successful
        """
        try:
            # SQL to create embeddings table with pgvector
            create_sql = f"""
            CREATE TABLE IF NOT EXISTS {table_name} (
                id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
                embedding vector({dimension}),
                metadata JSONB,
                created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
            );
            
            -- Create index for similarity search
            CREATE INDEX IF NOT EXISTS {table_name}_embedding_idx 
            ON {table_name} 
            USING ivfflat (embedding vector_cosine_ops)
            WITH (lists = 100);
            """
            
            # Execute SQL
            result = self.client.rpc('exec_sql', {'sql': create_sql}).execute()
            
            self.logger.info(f"Successfully created table: {table_name}")
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to create table {table_name}: {e}")
            return False
    
    def batch_upsert(self, embeddings_data: List[Tuple[List[float], Dict[str, Any]]]) -> List[str]:
        """
        Batch upsert multiple embeddings.
        
        Args:
            embeddings_data: List of (embedding, metadata) tuples
            
        Returns:
            List of IDs for the inserted embeddings
        """
        try:
            table_name = self.config.get('table', 'embeddings')
            
            # Prepare batch data
            batch_data = [
                {
                    'embedding': embedding,
                    'metadata': metadata
                }
                for embedding, metadata in embeddings_data
            ]
            
            # Insert batch
            result = self.client.table(table_name).upsert(batch_data).execute()
            
            if result.data:
                ids = [str(item.get('id')) for item in result.data]
                self.logger.info(f"Successfully batch upserted {len(ids)} embeddings")
                return ids
            else:
                raise Exception("No data returned from batch upsert operation")
                
        except Exception as e:
            self.logger.error(f"Failed to batch upsert embeddings: {e}")
            raise 