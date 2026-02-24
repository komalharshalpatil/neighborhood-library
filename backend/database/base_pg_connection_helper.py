from abc import ABC, abstractmethod
from psycopg2.extras import DictCursor, RealDictCursor
from psycopg2 import sql
from logging_config import get_logger

logger = get_logger(__name__)


class BasePgConnectionHelper(ABC):
    """
    Base class for PostgreSQL connection handling.
    Provides cursor type options and common functionality.
    """

    # Whitelist of allowed schema names to prevent SQL injection
    ALLOWED_SCHEMAS = {'public', 'library', 'test', 'staging', 'production'}

    def __init__(self, host, user, password, db_name, schema='public'):
        self._host = host
        self._user = user
        self._password = password
        self._db_name = db_name
        self._schema = self._validate_schema(schema)

    def _validate_schema(self, schema: str) -> str:
        """Validate schema name against whitelist to prevent SQL injection."""
        if not schema:
            return 'public'
        
        # Normalize and validate
        normalized = schema.strip().lower()
        if normalized not in self.ALLOWED_SCHEMAS:
            logger.warning("Invalid schema name attempted", schema=schema)
            raise ValueError(f"Invalid schema name: {schema}. Allowed: {self.ALLOWED_SCHEMAS}")
        
        return normalized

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
        """Set the schema search path for multi-tenant isolation.
        
        Uses psycopg2.sql module for safe identifier quoting to prevent SQL injection.
        """
        cursor = connection.cursor()
        try:
            # Use sql.Identifier for safe schema name quoting
            query = sql.SQL("SET search_path TO {schema}, public").format(
                schema=sql.Identifier(self._schema)
            )
            cursor.execute(query)
            logger.debug("Search path set", schema=self._schema)
        finally:
            cursor.close()

    @property
    def schema(self):
        return self._schema

    @property
    def db_name(self):
        return self._db_name
