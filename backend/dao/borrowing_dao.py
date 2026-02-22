class BorrowingDAO:
    """Data Access Object for Borrowing entity."""

    def __init__(self, cursor):
        self._cursor = cursor

    def create(self, data):
        """Create a new borrowing record."""
        self._cursor.execute("""
            INSERT INTO borrowings (book_id, member_id, borrow_date, due_date, notes)
            VALUES (%s, %s, NOW(), %s, %s)
            RETURNING *
        """, (data['book_id'], data['member_id'], data['due_date'], data.get('notes')))
        return self._cursor.fetchone()

    def update(self, borrowing_id, data):
        """Update a borrowing record."""
        self._cursor.execute("""
            UPDATE borrowings SET
                status = COALESCE(%s, status),
                return_date = COALESCE(%s, return_date),
                fine_amount = COALESCE(%s, fine_amount)
            WHERE id = %s
            RETURNING *
        """, (data.get('status'), data.get('return_date'), data.get('fine_amount'), borrowing_id))
        return self._cursor.fetchone()

    def get_active_by_book_and_member(self, book_id, member_id):
        """Get active borrowing for a specific book and member."""
        self._cursor.execute("""
            SELECT * FROM borrowings 
            WHERE book_id = %s AND member_id = %s AND status = 'borrowed'
        """, (book_id, member_id))
        return self._cursor.fetchone()

    def get_all_borrowed(self, fine_per_day):
        """Get all currently borrowed books with details."""
        self._cursor.execute("""
            SELECT b.*, bk.title, bk.author, m.name as member_name, m.email as member_email,
                   CASE WHEN b.due_date < CURRENT_TIMESTAMP THEN TRUE ELSE FALSE END as is_overdue,
                   CASE WHEN b.due_date < CURRENT_TIMESTAMP 
                        THEN (EXTRACT(DAY FROM (CURRENT_TIMESTAMP - b.due_date)) * %s) 
                        ELSE 0 END as fine_amount
            FROM borrowings b
            JOIN books bk ON b.book_id = bk.id
            JOIN members m ON b.member_id = m.id
            WHERE b.status = 'borrowed'
            ORDER BY b.borrow_date DESC
        """, (fine_per_day,))
        return self._cursor.fetchall()

    def get_overdue(self, fine_per_day):
        """Get all overdue books."""
        self._cursor.execute("""
            SELECT b.*, bk.title, bk.author, m.name as member_name, m.email as member_email,
                   EXTRACT(DAY FROM (CURRENT_TIMESTAMP - b.due_date))::integer as days_overdue,
                   (EXTRACT(DAY FROM (CURRENT_TIMESTAMP - b.due_date)) * %s) as calculated_fine
            FROM borrowings b
            JOIN books bk ON b.book_id = bk.id
            JOIN members m ON b.member_id = m.id
            WHERE b.status = 'borrowed' AND b.due_date < CURRENT_TIMESTAMP
            ORDER BY b.due_date
        """, (fine_per_day,))
        return self._cursor.fetchall()

    def has_active_borrowing_for_book(self, book_id):
        """Check if a book has any active borrowings."""
        self._cursor.execute("""
            SELECT COUNT(*) as count FROM borrowings 
            WHERE book_id = %s AND status = 'borrowed'
        """, (book_id,))
        result = self._cursor.fetchone()
        return result['count'] > 0

    def has_active_borrowing_for_member(self, member_id):
        """Check if a member has any active borrowings."""
        self._cursor.execute("""
            SELECT COUNT(*) as count FROM borrowings 
            WHERE member_id = %s AND status = 'borrowed'
        """, (member_id,))
        result = self._cursor.fetchone()
        return result['count'] > 0

    def count_active_borrowings_for_member(self, member_id):
        """Count how many books a member currently has borrowed."""
        self._cursor.execute("""
            SELECT COUNT(*) as count FROM borrowings 
            WHERE member_id = %s AND status = 'borrowed'
        """, (member_id,))
        result = self._cursor.fetchone()
        return result['count']
