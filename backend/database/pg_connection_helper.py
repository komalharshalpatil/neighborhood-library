import os
from psycopg2 import OperationalError, DatabaseError
from .base_pg_connection_helper import BasePgConnectionHelper
from .connection_pool import get_pool, DatabaseConnectionError
from logging_config import get_logger

logger = get_logger(__name__)


class PgConnectionHelper(BasePgConnectionHelper):
    """
    PostgreSQL connection helper.
    Uses connection pooling for efficient resource management.
    """

    def __init__(self, host, user, password, db_name, schema='public'):
        super().__init__(host, user, password, db_name, schema)
        self._pool = get_pool()
        
        # Initialize pool if not already done
        if not self._pool.is_initialized:
            self._pool.initialize(host, user, password, db_name)

    def get_pg_conn(self):
        """Get a PostgreSQL connection from the pool."""
        try:
            return self._pool.get_connection()
        except Exception as e:
            logger.error("Failed to get database connection", error=str(e))
            raise DatabaseConnectionError(f"Failed to connect to database: {str(e)}")

    def return_connection(self, connection):
        """Return connection to the pool."""
        self._pool.return_connection(connection)


def get_connection_helper(schema='public'):
    """
    Factory function to create PgConnectionHelper from environment variables.
    
    Args:
        schema: Schema name for multi-tenant isolation (default: 'public')
    
    Returns:
        PgConnectionHelper instance
    
    Raises:
        DatabaseConnectionError: If connection configuration is invalid
    """
    try:
        # Read from environment variables
        host = os.environ.get('DB_HOST')
        user = os.environ.get('DB_USER')
        password = os.environ.get('DB_PASSWORD', '')
        db_name = os.environ.get('DB_NAME')
        
        if not host or not user or not db_name:
            raise DatabaseConnectionError(
                "Database configuration missing. Required environment variables: "
                "DB_HOST, DB_USER, DB_PASSWORD, DB_NAME"
            )
        
        return PgConnectionHelper(
            host=host,
            user=user,
            password=password,
            db_name=db_name,
            schema=schema
        )
    except ValueError as e:
        raise DatabaseConnectionError(str(e))
    except Exception as e:
        if isinstance(e, DatabaseConnectionError):
            raise
        raise DatabaseConnectionError(f"Failed to initialize database connection: {str(e)}")
