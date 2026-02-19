"""
Database Base - Abstract interface for database operations
"""
from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional, Tuple
from pathlib import Path


class DatabaseBackend(ABC):
    """
    Abstract base class for database backends
    
    Provides a clean interface for database operations,
    allowing easy switching between SQLite, PostgreSQL, MySQL, etc.
    """
    
    @abstractmethod
    def connect(self):
        """Establish database connection"""
        pass
    
    @abstractmethod
    def close(self):
        """Close database connection"""
        pass
    
    @abstractmethod
    def execute(
        self,
        query: str,
        params: Tuple = None
    ) -> 'Cursor':
        """
        Execute a query
        
        Args:
            query: SQL query string
            params: Query parameters (tuple)
        
        Returns:
            Database cursor
        """
        pass
    
    @abstractmethod
    def executescript(self, script: str):
        """
        Execute multiple SQL statements
        
        Args:
            script: SQL script string
        """
        pass
    
    @abstractmethod
    def commit(self):
        """Commit current transaction"""
        pass
    
    @abstractmethod
    def rollback(self):
        """Rollback current transaction"""
        pass
    
    @abstractmethod
    def fetchone(self, query: str, params: Tuple = None) -> Optional[Dict[str, Any]]:
        """
        Fetch single row as dictionary
        
        Args:
            query: SQL query
            params: Query parameters
        
        Returns:
            Single row as dict or None
        """
        pass
    
    @abstractmethod
    def fetchall(self, query: str, params: Tuple = None) -> List[Dict[str, Any]]:
        """
        Fetch all rows as list of dictionaries
        
        Args:
            query: SQL query
            params: Query parameters
        
        Returns:
            List of rows as dicts
        """
        pass
    
    @abstractmethod
    def insert(
        self,
        table: str,
        data: Dict[str, Any]
    ) -> int:
        """
        Insert a row into table
        
        Args:
            table: Table name
            data: Column-value pairs
        
        Returns:
            Last row ID
        """
        pass
    
    @abstractmethod
    def update(
        self,
        table: str,
        data: Dict[str, Any],
        where: Dict[str, Any]
    ) -> int:
        """
        Update rows in table
        
        Args:
            table: Table name
            data: Column-value pairs to update
            where: WHERE clause conditions
        
        Returns:
            Number of affected rows
        """
        pass
    
    @abstractmethod
    def delete(
        self,
        table: str,
        where: Dict[str, Any]
    ) -> int:
        """
        Delete rows from table
        
        Args:
            table: Table name
            where: WHERE clause conditions
        
        Returns:
            Number of affected rows
        """
        pass
