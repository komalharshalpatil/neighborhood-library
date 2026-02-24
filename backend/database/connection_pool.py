"""Database connection pooling using psycopg2."""
import os
from psycopg2 import pool
from psycopg2 import OperationalError
from logging_config import get_logger

logger = get_logger(__name__)


class DatabaseConnectionError(Exception):
    """Custom exception for database connection errors."""
    pass


class ConnectionPool:
    """Thread-safe connection pool singleton."""
    
    _instance = None
    _pool = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
    
    def initialize(self, host: str, user: str, password: str, db_name: str,
                   min_connections: int = 2, max_connections: int = 10):
        """Initialize the connection pool."""
        if self._pool is not None:
            logger.warning("Connection pool already initialized")
            return
        
        try:
            self._pool = pool.ThreadedConnectionPool(
                minconn=min_connections,
                maxconn=max_connections,
                host=host,
                user=user,
                password=password,
                database=db_name
            )
            logger.info("Connection pool initialized", 
                       host=host, database=db_name, 
                       min_conn=min_connections, max_conn=max_connections)
        except OperationalError as e:
            logger.error("Failed to create connection pool", error=str(e))
            raise DatabaseConnectionError(f"Failed to create connection pool: {str(e)}")
    
    def get_connection(self):
        """Get a connection from the pool."""
        if self._pool is None:
            raise DatabaseConnectionError("Connection pool not initialized")
        
        try:
            conn = self._pool.getconn()
            logger.debug("Connection acquired from pool")
            return conn
        except pool.PoolError as e:
            logger.error("Failed to get connection from pool", error=str(e))
            raise DatabaseConnectionError(f"Failed to get connection: {str(e)}")
    
    def return_connection(self, connection):
        """Return a connection to the pool."""
        if self._pool is None:
            return
        
        try:
            self._pool.putconn(connection)
            logger.debug("Connection returned to pool")
        except Exception as e:
            logger.warning("Error returning connection to pool", error=str(e))
    
    def close_all(self):
        """Close all connections in the pool."""
        if self._pool is not None:
            self._pool.closeall()
            self._pool = None
            logger.info("Connection pool closed")
    
    @property
    def is_initialized(self) -> bool:
        return self._pool is not None


# Global pool instance
_connection_pool = ConnectionPool()


def get_pool() -> ConnectionPool:
    """Get the global connection pool instance."""
    return _connection_pool


def init_pool_from_env():
    """Initialize pool from environment variables.
    
    Required environment variables:
        DB_HOST: Database host
        DB_USER: Database user
        DB_PASSWORD: Database password
        DB_NAME: Database name
    
    Optional environment variables:
        DB_POOL_MIN: Minimum pool connections (default: 2)
        DB_POOL_MAX: Maximum pool connections (default: 10)
    """
    host = os.environ.get('DB_HOST')
    user = os.environ.get('DB_USER')
    password = os.environ.get('DB_PASSWORD', '')
    db_name = os.environ.get('DB_NAME')
    
    if not host or not user or not db_name:
        raise DatabaseConnectionError(
            "Database configuration missing. Required environment variables: "
            "DB_HOST, DB_USER, DB_PASSWORD, DB_NAME"
        )
    
    min_conn = int(os.environ.get('DB_POOL_MIN', '2'))
    max_conn = int(os.environ.get('DB_POOL_MAX', '10'))
    
    _connection_pool.initialize(
        host=host,
        user=user,
        password=password,
        db_name=db_name,
        min_connections=min_conn,
        max_connections=max_conn
    )
