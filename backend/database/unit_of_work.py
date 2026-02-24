from .pg_connection_helper import get_connection_helper, PgConnectionHelper
from .connection_pool import DatabaseConnectionError
from logging_config import get_logger

logger = get_logger(__name__)


class UnitOfWork:
    """
    Unit of Work pattern implementation.
    Manages database transactions - commit, rollback, and connection lifecycle.
    Uses connection pooling for efficient resource management.
    """

    def __init__(self, schema='public'):
        self._schema = schema
        self._connection_helper = None
        self._connection = None
        self._cursor = None

    def __enter__(self):
        """Context manager entry - get connection and cursor."""
        try:
            self._connection_helper = get_connection_helper(self._schema)
            self._connection = self._connection_helper.get_pg_conn()
            
            # Set schema search path for multi-tenant support
            self._connection_helper.set_search_path(self._connection)
            
            # Get RealDictCursor for dict-like row access
            self._cursor = self._connection_helper.get_cursor(self._connection, 'real_dict')
            logger.debug("UnitOfWork started", schema=self._schema)
            return self
        except DatabaseConnectionError:
            raise
        except Exception as e:
            logger.error("Failed to establish database connection", error=str(e))
            raise DatabaseConnectionError(f"Failed to establish database connection: {str(e)}")

    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit - handle commit/rollback and cleanup."""
        try:
            if exc_type is not None:
                logger.warning("Rolling back transaction due to exception", 
                             exception_type=exc_type.__name__ if exc_type else None)
                self.rollback()
        finally:
            self.close()
        return False  # Don't suppress exceptions

    @property
    def cursor(self):
        """Get the current cursor."""
        if self._cursor is None:
            raise DatabaseConnectionError("No active database cursor")
        return self._cursor

    @property
    def connection(self):
        """Get the current connection."""
        if self._connection is None:
            raise DatabaseConnectionError("No active database connection")
        return self._connection

    def commit(self):
        """Commit the current transaction."""
        if self._connection:
            try:
                self._connection.commit()
                logger.debug("Transaction committed")
            except Exception as e:
                logger.error("Failed to commit transaction", error=str(e))
                raise DatabaseConnectionError(f"Failed to commit transaction: {str(e)}")

    def rollback(self):
        """Rollback the current transaction."""
        if self._connection:
            try:
                self._connection.rollback()
                logger.debug("Transaction rolled back")
            except Exception:
                pass  # Ignore rollback errors during cleanup

    def close(self):
        """Close cursor and return connection to pool."""
        try:
            if self._cursor:
                self._cursor.close()
                self._cursor = None
        except Exception:
            pass  # Ignore close errors
        
        try:
            if self._connection and self._connection_helper:
                # Return connection to pool instead of closing
                self._connection_helper.return_connection(self._connection)
                self._connection = None
                logger.debug("Connection returned to pool")
        except Exception as e:
            logger.warning("Error returning connection to pool", error=str(e))
