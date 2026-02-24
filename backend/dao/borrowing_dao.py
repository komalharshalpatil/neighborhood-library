from interfaces import IBorrowingDAO
from logging_config import get_logger

logger = get_logger(__name__)

# Explicit column list to avoid SELECT *
BORROWING_COLUMNS = """
    id, book_id, member_id, borrow_date, due_date, 
    return_date, status, fine_amount, notes, created_at, updated_at
"""


class BorrowingDAO(IBorrowingDAO):
    """Data Access Object for Borrowing entity."""

    def __init__(self, cursor):
        self._cursor = cursor

    def create(self, data):
        """Create a new borrowing record."""
        self._cursor.execute(f"""
            INSERT INTO borrowings (book_id, member_id, borrow_date, due_date, notes)
            VALUES (%s, %s, NOW(), %s, %s)
            RETURNING {BORROWING_COLUMNS}
        """, (data['book_id'], data['member_id'], data['due_date'], data.get('notes')))
        result = self._cursor.fetchone()
        logger.info("Borrowing created", borrowing_id=result['id'], 
                   book_id=data['book_id'], member_id=data['member_id'])
        return result

    def update(self, borrowing_id, data):
        """Update a borrowing record."""
        self._cursor.execute(f"""
            UPDATE borrowings SET
                status = COALESCE(%s, status),
                return_date = COALESCE(%s, return_date),
                fine_amount = COALESCE(%s, fine_amount)
            WHERE id = %s
            RETURNING {BORROWING_COLUMNS}
        """, (data.get('status'), data.get('return_date'), data.get('fine_amount'), borrowing_id))
        result = self._cursor.fetchone()
        logger.info("Borrowing updated", borrowing_id=borrowing_id, status=data.get('status'))
        return result

    def get_by_id(self, borrowing_id):
        """Get a borrowing record by ID."""
        self._cursor.execute(f"""
            SELECT b.id, b.book_id, b.member_id, b.borrow_date, b.due_date,
                   b.return_date, b.status, b.fine_amount, b.notes,
                   b.created_at, b.updated_at,
                   bk.title, bk.author, m.name as member_name, m.email as member_email
            FROM borrowings b
            JOIN books bk ON b.book_id = bk.id
            JOIN members m ON b.member_id = m.id
            WHERE b.id = %s
        """, (borrowing_id,))
        result = self._cursor.fetchone()
        if result:
            logger.debug("Borrowing found", borrowing_id=borrowing_id)
        else:
            logger.debug("Borrowing not found", borrowing_id=borrowing_id)
        return result

    def get_active_by_book_and_member(self, book_id, member_id):
        """Get active borrowing for a specific book and member."""
        self._cursor.execute(f"""
            SELECT {BORROWING_COLUMNS} FROM borrowings 
            WHERE book_id = %s AND member_id = %s AND status = 'borrowed'
        """, (book_id, member_id))
        return self._cursor.fetchone()

    def get_all_borrowed(self, fine_per_day, limit=100, offset=0):
        """Get all currently borrowed books with details and pagination.
        
        Uses GREATEST and proper interval arithmetic for accurate fine calculation.
        """
        # Fixed fine calculation: use EXTRACT(EPOCH) for accurate day calculation
        self._cursor.execute("""
            SELECT b.id, b.book_id, b.member_id, b.borrow_date, b.due_date,
                   b.return_date, b.status, b.fine_amount, b.notes,
                   b.created_at, b.updated_at,
                   bk.title, bk.author, 
                   m.name as member_name, m.email as member_email,
                   CASE WHEN b.due_date < CURRENT_TIMESTAMP THEN TRUE ELSE FALSE END as is_overdue,
                   CASE WHEN b.due_date < CURRENT_TIMESTAMP 
                        THEN GREATEST(0, FLOOR(EXTRACT(EPOCH FROM (CURRENT_TIMESTAMP - b.due_date)) / 86400)) * %s
                        ELSE 0 END as calculated_fine
            FROM borrowings b
            JOIN books bk ON b.book_id = bk.id
            JOIN members m ON b.member_id = m.id
            WHERE b.status = 'borrowed'
            ORDER BY b.borrow_date DESC
            LIMIT %s OFFSET %s
        """, (fine_per_day, limit, offset))
        result = self._cursor.fetchall()
        logger.debug("Fetched borrowed books", count=len(result), limit=limit, offset=offset)
        return result

    def count_borrowed(self):
        """Count total currently borrowed books."""
        self._cursor.execute("""
            SELECT COUNT(*) as total FROM borrowings WHERE status = 'borrowed'
        """)
        result = self._cursor.fetchone()
        return result['total'] if result else 0

    def get_overdue(self, fine_per_day, limit=100, offset=0):
        """Get all overdue books with pagination.
        
        Uses EXTRACT(EPOCH) for accurate day calculation instead of EXTRACT(DAY FROM interval).
        """
        self._cursor.execute("""
            SELECT b.id, b.book_id, b.member_id, b.borrow_date, b.due_date,
                   b.return_date, b.status, b.fine_amount, b.notes,
                   b.created_at, b.updated_at,
                   bk.title, bk.author, 
                   m.name as member_name, m.email as member_email,
                   GREATEST(0, FLOOR(EXTRACT(EPOCH FROM (CURRENT_TIMESTAMP - b.due_date)) / 86400))::integer as days_overdue,
                   GREATEST(0, FLOOR(EXTRACT(EPOCH FROM (CURRENT_TIMESTAMP - b.due_date)) / 86400)) * %s as calculated_fine
            FROM borrowings b
            JOIN books bk ON b.book_id = bk.id
            JOIN members m ON b.member_id = m.id
            WHERE b.status = 'borrowed' AND b.due_date < CURRENT_TIMESTAMP
            ORDER BY b.due_date
            LIMIT %s OFFSET %s
        """, (fine_per_day, limit, offset))
        result = self._cursor.fetchall()
        logger.debug("Fetched overdue books", count=len(result))
        return result

    def count_overdue(self):
        """Count total overdue books."""
        self._cursor.execute("""
            SELECT COUNT(*) as total FROM borrowings 
            WHERE status = 'borrowed' AND due_date < CURRENT_TIMESTAMP
        """)
        result = self._cursor.fetchone()
        return result['total'] if result else 0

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
