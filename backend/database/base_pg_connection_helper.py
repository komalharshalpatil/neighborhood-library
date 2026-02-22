from abc import ABC, abstractmethod
from psycopg2.extras import DictCursor, RealDictCursor


class BasePgConnectionHelper(ABC):
    """
    Base class for PostgreSQL connection handling.
    Provides cursor type options and common functionality.
    """

    def __init__(self, host, user, password, db_name, schema='public'):
        self._host = host
        self._user = user
        self._password = password
        self._db_name = db_name
        self._schema = schema

    @abstractmethod
    def get_pg_conn(self):
        """Create and return a PostgreSQL connection."""
        pass

    def get_cursor(self, connection, cursor_type='real_dict'):
        """
        Get a cursor with specified type.
        
        Args:
            connection: PostgreSQL connection object
            cursor_type: 'dict' for DictCursor, 'real_dict' for RealDictCursor
        
        Returns:
            Cursor object
        """
        if cursor_type == 'dict':
            return connection.cursor(cursor_factory=DictCursor)
        else:
            return connection.cursor(cursor_factory=RealDictCursor)

    def set_search_path(self, connection):
        """Set the schema search path for multi-tenant isolation."""
        cursor = connection.cursor()
        cursor.execute(f"SET search_path TO {self._schema}, public")
        cursor.close()

    @property
    def schema(self):
        return self._schema

    @property
    def db_name(self):
        return self._db_name
