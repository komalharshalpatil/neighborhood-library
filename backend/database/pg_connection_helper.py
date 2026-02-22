import psycopg2
from psycopg2 import OperationalError, DatabaseError
from .base_pg_connection_helper import BasePgConnectionHelper
from .configuration_reader import ConfigurationReader


class DatabaseConnectionError(Exception):
    """Custom exception for database connection errors."""
    pass


class PgConnectionHelper(BasePgConnectionHelper):
    """
    PostgreSQL connection helper.
    Creates single connection per request (no pooling).
    """

    def get_pg_conn(self):
        """Create and return a PostgreSQL connection."""
        try:
            return psycopg2.connect(
                "dbname='%s' host='%s' user='%s' password='%s'" % (
                    self._db_name, self._host, self._user, self._password
                )
            )
        except OperationalError as e:
            raise DatabaseConnectionError(f"Failed to connect to database: {str(e)}")
        except DatabaseError as e:
            raise DatabaseConnectionError(f"Database error: {str(e)}")


def get_connection_helper(schema='public'):
    """
    Factory function to create PgConnectionHelper from config.
    
    Args:
        schema: Schema name for multi-tenant isolation (default: 'public')
    
    Returns:
        PgConnectionHelper instance
    
    Raises:
        DatabaseConnectionError: If connection string is invalid or missing
    """
    try:
        configuration = ConfigurationReader.get_instance()
        conn_string = configuration.get_connection_string()
        
        if not conn_string:
            raise DatabaseConnectionError("Database connection string not configured")
        
        parts = conn_string.split(',')
        if len(parts) != 4:
            raise DatabaseConnectionError("Invalid connection string format. Expected: host,user,password,database")
        
        return PgConnectionHelper(
            host=parts[0].strip(),
            user=parts[1].strip(),
            password=parts[2].strip(),
            db_name=parts[3].strip(),
            schema=schema
        )
    except Exception as e:
        if isinstance(e, DatabaseConnectionError):
            raise
        raise DatabaseConnectionError(f"Failed to initialize database connection: {str(e)}")
