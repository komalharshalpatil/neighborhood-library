from .pg_connection_helper import get_connection_helper, DatabaseConnectionError


class UnitOfWork:
    """
    Unit of Work pattern implementation.
    Manages database transactions - commit, rollback, and connection lifecycle.
    Creates single connection per request.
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
            return self
        except DatabaseConnectionError:
            raise
        except Exception as e:
            raise DatabaseConnectionError(f"Failed to establish database connection: {str(e)}")

    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit - handle commit/rollback and cleanup."""
        try:
            if exc_type is not None:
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
            except Exception as e:
                raise DatabaseConnectionError(f"Failed to commit transaction: {str(e)}")

    def rollback(self):
        """Rollback the current transaction."""
        if self._connection:
            try:
                self._connection.rollback()
            except Exception:
                pass  # Ignore rollback errors during cleanup

    def close(self):
        """Close cursor and connection."""
        try:
            if self._cursor:
                self._cursor.close()
                self._cursor = None
        except Exception:
            pass  # Ignore close errors
        try:
            if self._connection:
                self._connection.close()
                self._connection = None
        except Exception:
            pass  # Ignore close errors
