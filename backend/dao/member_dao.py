class MemberDAO:
    """Data Access Object for Member entity."""

    def __init__(self, cursor):
        self._cursor = cursor

    def get_all(self, search=None):
        """Get all members, optionally filtered by search term."""
        if search:
            self._cursor.execute("""
                SELECT * FROM members 
                WHERE name ILIKE %s OR email ILIKE %s
                ORDER BY name
            """, (f'%{search}%', f'%{search}%'))
        else:
            self._cursor.execute("SELECT * FROM members ORDER BY name")
        return self._cursor.fetchall()

    def get_by_id(self, member_id):
        """Get a member by ID."""
        self._cursor.execute("SELECT * FROM members WHERE id = %s", (member_id,))
        return self._cursor.fetchone()

    def get_by_email(self, email):
        """Get a member by email."""
        self._cursor.execute("SELECT * FROM members WHERE email = %s", (email,))
        return self._cursor.fetchone()

    def create(self, data):
        """Create a new member."""
        self._cursor.execute("""
            INSERT INTO members (name, email, phone, address)
            VALUES (%s, %s, %s, %s)
            RETURNING *
        """, (data['name'], data['email'], data.get('phone'), data.get('address')))
        return self._cursor.fetchone()

    def update(self, member_id, data):
        """Update a member."""
        self._cursor.execute("""
            UPDATE members SET
                name = COALESCE(%s, name),
                email = COALESCE(%s, email),
                phone = COALESCE(%s, phone),
                address = COALESCE(%s, address),
                is_active = COALESCE(%s, is_active)
            WHERE id = %s
            RETURNING *
        """, (
            data.get('name'), data.get('email'), data.get('phone'),
            data.get('address'), data.get('is_active'), member_id
        ))
        return self._cursor.fetchone()

    def delete(self, member_id):
        """Delete a member."""
        self._cursor.execute("DELETE FROM members WHERE id = %s RETURNING id", (member_id,))
        return self._cursor.fetchone()
