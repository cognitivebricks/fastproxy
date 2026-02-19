"""
SQLite Database Backend - SQLite implementation of database abstraction layer
"""
import sqlite3
import logging
from typing import List, Dict, Any, Optional, Tuple
from pathlib import Path

from database.base import DatabaseBackend

logger = logging.getLogger(__name__)


class SQLiteDatabase(DatabaseBackend):
    """
    SQLite database backend implementation
    
    Features:
    - Connection management
    - Row-to-dict conversion
    - Helper methods for common operations
    - WAL mode for better concurrency
    """
    
    def __init__(self, db_path: str, check_same_thread: bool = False):
        """
        Initialize SQLite database
        
        Args:
            db_path: Path to SQLite database file
            check_same_thread: SQLite thread safety check
        """
        self.db_path = Path(db_path)
        self.check_same_thread = check_same_thread
        self.conn = None
        
        # Ensure parent directory exists
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
    
    def connect(self):
        """Establish database connection"""
        try:
            if self.conn is None:
                self.conn = sqlite3.connect(
                    str(self.db_path),
                    check_same_thread=self.check_same_thread
                )
                # Enable row factory for dict-like access
                self.conn.row_factory = sqlite3.Row
                # Enable WAL mode for better concurrency
                self.conn.execute("PRAGMA journal_mode=WAL")
                logger.debug(f"Connected to SQLite database: {self.db_path}")
            return self.conn
        
        except sqlite3.OperationalError as e:
            logger.error(f"Database connection error (operational): {e}")
            raise
        except sqlite3.DatabaseError as e:
            logger.error(f"Database connection error: {e}")
            raise
        except Exception as e:
            logger.error(f"Unexpected error connecting to database: {e}")
            raise
    
    def close(self):
        """Close database connection"""
        if self.conn:
            self.conn.close()
            self.conn = None
            logger.debug(f"Closed SQLite database: {self.db_path}")
    
    def execute(self, query: str, params: Tuple = None):
        """
        Execute a query
        
        Args:
            query: SQL query string
            params: Query parameters
        
        Returns:
            Cursor object
        
        Raises:
            sqlite3.Error: For database errors
        """
        try:
            if self.conn is None:
                self.connect()
            
            if params:
                return self.conn.execute(query, params)
            else:
                return self.conn.execute(query)
        
        except sqlite3.IntegrityError as e:
            logger.error(f"Database integrity error: {e} | Query: {query[:100]}")
            raise
        except sqlite3.OperationalError as e:
            logger.error(f"Database operational error: {e} | Query: {query[:100]}")
            raise
        except sqlite3.ProgrammingError as e:
            logger.error(f"Database programming error: {e} | Query: {query[:100]}")
            raise
        except sqlite3.Error as e:
            logger.error(f"Database error: {e} | Query: {query[:100]}")
            raise
        except Exception as e:
            logger.error(f"Unexpected database error: {e} | Query: {query[:100]}")
            raise
    
    def executescript(self, script: str):
        """
        Execute multiple SQL statements
        
        Args:
            script: SQL script string
        """
        if self.conn is None:
            self.connect()
        
        self.conn.executescript(script)
    
    def commit(self):
        """Commit current transaction"""
        if self.conn:
            self.conn.commit()
    
    def rollback(self):
        """Rollback current transaction"""
        if self.conn:
            self.conn.rollback()
    
    def fetchone(self, query: str, params: Tuple = None) -> Optional[Dict[str, Any]]:
        """
        Fetch single row as dictionary
        
        Args:
            query: SQL query
            params: Query parameters
        
        Returns:
            Single row as dict or None
        
        Raises:
            sqlite3.Error: For database errors
        """
        try:
            cursor = self.execute(query, params)
            row = cursor.fetchone()
            
            if row:
                return dict(row)
            return None
        
        except sqlite3.Error:
            raise
        except Exception as e:
            logger.error(f"Error fetching row: {e}")
            raise
    
    def fetchall(self, query: str, params: Tuple = None) -> List[Dict[str, Any]]:
        """
        Fetch all rows as list of dictionaries
        
        Args:
            query: SQL query
            params: Query parameters
        
        Returns:
            List of rows as dicts
        
        Raises:
            sqlite3.Error: For database errors
        """
        try:
            cursor = self.execute(query, params)
            rows = cursor.fetchall()
            
            return [dict(row) for row in rows]
        
        except sqlite3.Error:
            raise
        except Exception as e:
            logger.error(f"Error fetching rows: {e}")
            raise
    
    def insert(self, table: str, data: Dict[str, Any]) -> int:
        """
        Insert a row into table
        
        Args:
            table: Table name
            data: Column-value pairs
        
        Returns:
            Last row ID
        
        Raises:
            sqlite3.IntegrityError: If constraint violation
            sqlite3.Error: For other database errors
        """
        try:
            columns = ', '.join(data.keys())
            placeholders = ', '.join(['?' for _ in data])
            query = f"INSERT INTO {table} ({columns}) VALUES ({placeholders})"
            
            cursor = self.execute(query, tuple(data.values()))
            self.commit()
            
            return cursor.lastrowid
        
        except sqlite3.IntegrityError as e:
            logger.error(f"Integrity error inserting into {table}: {e}")
            self.rollback()
            raise
        except sqlite3.Error as e:
            logger.error(f"Database error inserting into {table}: {e}")
            self.rollback()
            raise
        except Exception as e:
            logger.error(f"Unexpected error inserting into {table}: {e}")
            self.rollback()
            raise
    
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
        
        Raises:
            sqlite3.Error: For database errors
        """
        try:
            set_clause = ', '.join([f"{k} = ?" for k in data.keys()])
            where_clause = ' AND '.join([f"{k} = ?" for k in where.keys()])
            
            query = f"UPDATE {table} SET {set_clause} WHERE {where_clause}"
            params = tuple(data.values()) + tuple(where.values())
            
            cursor = self.execute(query, params)
            self.commit()
            
            return cursor.rowcount
        
        except sqlite3.Error as e:
            logger.error(f"Database error updating {table}: {e}")
            self.rollback()
            raise
        except Exception as e:
            logger.error(f"Unexpected error updating {table}: {e}")
            self.rollback()
            raise
    
    def delete(self, table: str, where: Dict[str, Any]) -> int:
        """
        Delete rows from table
        
        Args:
            table: Table name
            where: WHERE clause conditions
        
        Returns:
            Number of affected rows
        
        Raises:
            sqlite3.Error: For database errors
        """
        try:
            where_clause = ' AND '.join([f"{k} = ?" for k in where.keys()])
            query = f"DELETE FROM {table} WHERE {where_clause}"
            
            cursor = self.execute(query, tuple(where.values()))
            self.commit()
            
            return cursor.rowcount
        
        except sqlite3.Error as e:
            logger.error(f"Database error deleting from {table}: {e}")
            self.rollback()
            raise
        except Exception as e:
            logger.error(f"Unexpected error deleting from {table}: {e}")
            self.rollback()
            raise
    
    def table_exists(self, table_name: str) -> bool:
        """
        Check if table exists
        
        Args:
            table_name: Table name to check
        
        Returns:
            True if table exists
        """
        query = """
            SELECT name FROM sqlite_master 
            WHERE type='table' AND name=?
        """
        result = self.fetchone(query, (table_name,))
        return result is not None
    
    def init_schema(self, schema: str):
        """
        Initialize database schema
        
        Args:
            schema: SQL schema script
        
        Raises:
            sqlite3.Error: For database errors
        """
        try:
            self.executescript(schema)
            self.commit()
            logger.info(f"Database schema initialized: {self.db_path}")
        
        except sqlite3.Error as e:
            logger.error(f"Error initializing schema: {e}")
            self.rollback()
            raise
        except Exception as e:
            logger.error(f"Unexpected error initializing schema: {e}")
            self.rollback()
            raise
    
    def __enter__(self):
        """Context manager entry"""
        try:
            self.connect()
            return self
        except Exception as e:
            logger.error(f"Error in context manager entry: {e}")
            raise
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit"""
        try:
            if exc_type is not None:
                logger.debug(f"Rolling back transaction due to exception: {exc_type.__name__}")
                self.rollback()
            else:
                self.commit()
        except Exception as e:
            logger.error(f"Error in context manager exit: {e}")
        finally:
            try:
                self.close()
            except Exception as e:
                logger.error(f"Error closing database connection: {e}")
