from interfaces import IMemberDAO
from logging_config import get_logger

logger = get_logger(__name__)

# Explicit column list to avoid SELECT *
MEMBER_COLUMNS = """
    id, name, email, phone, address, membership_date, 
    is_active, created_at, updated_at
"""


class MemberDAO(IMemberDAO):
    """Data Access Object for Member entity."""

    def __init__(self, cursor):
        self._cursor = cursor

    def get_all(self, search=None, limit=100, offset=0):
        """Get all members with pagination, optionally filtered by search term."""
        if search:
            self._cursor.execute(f"""
                SELECT {MEMBER_COLUMNS} FROM members 
                WHERE name ILIKE %s OR email ILIKE %s
                ORDER BY name
                LIMIT %s OFFSET %s
            """, (f'%{search}%', f'%{search}%', limit, offset))
        else:
            self._cursor.execute(f"""
                SELECT {MEMBER_COLUMNS} FROM members 
                ORDER BY name
                LIMIT %s OFFSET %s
            """, (limit, offset))
        
        result = self._cursor.fetchall()
        logger.debug("Fetched members", count=len(result), search=search, limit=limit, offset=offset)
        return result

    def count(self, search=None):
        """Count total members, optionally filtered by search term."""
        if search:
            self._cursor.execute("""
                SELECT COUNT(*) as total FROM members 
                WHERE name ILIKE %s OR email ILIKE %s
            """, (f'%{search}%', f'%{search}%'))
        else:
            self._cursor.execute("SELECT COUNT(*) as total FROM members")
        
        result = self._cursor.fetchone()
        return result['total'] if result else 0

    def get_by_id(self, member_id):
        """Get a member by ID."""
        self._cursor.execute(f"SELECT {MEMBER_COLUMNS} FROM members WHERE id = %s", (member_id,))
        result = self._cursor.fetchone()
        if result:
            logger.debug("Member found", member_id=member_id)
        else:
            logger.debug("Member not found", member_id=member_id)
        return result

    def get_by_email(self, email):
        """Get a member by email."""
        self._cursor.execute(f"SELECT {MEMBER_COLUMNS} FROM members WHERE email = %s", (email,))
        return self._cursor.fetchone()

    def create(self, data):
        """Create a new member."""
        self._cursor.execute(f"""
            INSERT INTO members (name, email, phone, address)
            VALUES (%s, %s, %s, %s)
            RETURNING {MEMBER_COLUMNS}
        """, (data['name'], data['email'], data.get('phone'), data.get('address')))
        result = self._cursor.fetchone()
        logger.info("Member created", member_id=result['id'], email=data['email'])
        return result

    def update(self, member_id, data):
        """Update a member."""
        self._cursor.execute(f"""
            UPDATE members SET
                name = COALESCE(%s, name),
                email = COALESCE(%s, email),
                phone = COALESCE(%s, phone),
                address = COALESCE(%s, address),
                is_active = COALESCE(%s, is_active)
            WHERE id = %s
            RETURNING {MEMBER_COLUMNS}
        """, (
            data.get('name'), data.get('email'), data.get('phone'),
            data.get('address'), data.get('is_active'), member_id
        ))
        result = self._cursor.fetchone()
        logger.info("Member updated", member_id=member_id)
        return result

    def delete(self, member_id):
        """Delete a member."""
        self._cursor.execute("DELETE FROM members WHERE id = %s RETURNING id", (member_id,))
        result = self._cursor.fetchone()
        if result:
            logger.info("Member deleted", member_id=member_id)
        return result
