from interfaces import IBookDAO
from logging_config import get_logger

logger = get_logger(__name__)

# Explicit column list to avoid SELECT *
BOOK_COLUMNS = """
    id, title, author, isbn, publisher, publication_year, 
    genre, total_copies, available_copies, created_at, updated_at
"""


class BookDAO(IBookDAO):
    """Data Access Object for Book entity."""

    def __init__(self, cursor):
        self._cursor = cursor

    def get_all(self, search=None, limit=100, offset=0):
        """Get all books with pagination, optionally filtered by search term."""
        if search:
            self._cursor.execute(f"""
                SELECT {BOOK_COLUMNS} FROM books 
                WHERE title ILIKE %s OR author ILIKE %s OR isbn ILIKE %s
                ORDER BY title
                LIMIT %s OFFSET %s
            """, (f'%{search}%', f'%{search}%', f'%{search}%', limit, offset))
        else:
            self._cursor.execute(f"""
                SELECT {BOOK_COLUMNS} FROM books 
                ORDER BY title
                LIMIT %s OFFSET %s
            """, (limit, offset))
        
        result = self._cursor.fetchall()
        logger.debug("Fetched books", count=len(result), search=search, limit=limit, offset=offset)
        return result

    def count(self, search=None):
        """Count total books, optionally filtered by search term."""
        if search:
            self._cursor.execute("""
                SELECT COUNT(*) as total FROM books 
                WHERE title ILIKE %s OR author ILIKE %s OR isbn ILIKE %s
            """, (f'%{search}%', f'%{search}%', f'%{search}%'))
        else:
            self._cursor.execute("SELECT COUNT(*) as total FROM books")
        
        result = self._cursor.fetchone()
        return result['total'] if result else 0

    def get_by_id(self, book_id):
        """Get a book by ID."""
        self._cursor.execute(f"SELECT {BOOK_COLUMNS} FROM books WHERE id = %s", (book_id,))
        result = self._cursor.fetchone()
        if result:
            logger.debug("Book found", book_id=book_id)
        else:
            logger.debug("Book not found", book_id=book_id)
        return result

    def create(self, data):
        """Create a new book."""
        self._cursor.execute(f"""
            INSERT INTO books (title, author, isbn, publisher, publication_year, genre, total_copies, available_copies)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
            RETURNING {BOOK_COLUMNS}
        """, (
            data['title'], data['author'], data.get('isbn'),
            data.get('publisher'), data.get('publication_year'),
            data.get('genre'), data.get('total_copies', 1), data.get('total_copies', 1)
        ))
        result = self._cursor.fetchone()
        logger.info("Book created", book_id=result['id'], title=data['title'])
        return result

    def update(self, book_id, data):
        """Update a book."""
        # If total_copies is being updated, adjust available_copies accordingly
        if data.get('total_copies') is not None:
            # Get current book data
            self._cursor.execute(
                "SELECT total_copies, available_copies FROM books WHERE id = %s", 
                (book_id,)
            )
            current = self._cursor.fetchone()
            if current:
                old_total = current['total_copies']
                new_total = data['total_copies']
                difference = new_total - old_total
                new_available = max(0, current['available_copies'] + difference)
                
                self._cursor.execute(f"""
                    UPDATE books SET
                        title = COALESCE(%s, title),
                        author = COALESCE(%s, author),
                        isbn = COALESCE(%s, isbn),
                        publisher = COALESCE(%s, publisher),
                        publication_year = COALESCE(%s, publication_year),
                        genre = COALESCE(%s, genre),
                        total_copies = %s,
                        available_copies = %s
                    WHERE id = %s
                    RETURNING {BOOK_COLUMNS}
                """, (
                    data.get('title'), data.get('author'), data.get('isbn'),
                    data.get('publisher'), data.get('publication_year'),
                    data.get('genre'), new_total, new_available, book_id
                ))
                result = self._cursor.fetchone()
                logger.info("Book updated", book_id=book_id)
                return result
        
        # If total_copies not being updated, use original logic
        self._cursor.execute(f"""
            UPDATE books SET
                title = COALESCE(%s, title),
                author = COALESCE(%s, author),
                isbn = COALESCE(%s, isbn),
                publisher = COALESCE(%s, publisher),
                publication_year = COALESCE(%s, publication_year),
                genre = COALESCE(%s, genre)
            WHERE id = %s
            RETURNING {BOOK_COLUMNS}
        """, (
            data.get('title'), data.get('author'), data.get('isbn'),
            data.get('publisher'), data.get('publication_year'),
            data.get('genre'), book_id
        ))
        result = self._cursor.fetchone()
        logger.info("Book updated", book_id=book_id)
        return result

    def delete(self, book_id):
        """Delete a book."""
        self._cursor.execute("DELETE FROM books WHERE id = %s RETURNING id", (book_id,))
        result = self._cursor.fetchone()
        if result:
            logger.info("Book deleted", book_id=book_id)
        return result

    def decrement_available(self, book_id):
        """Decrement available copies by 1."""
        self._cursor.execute(
            "UPDATE books SET available_copies = available_copies - 1 WHERE id = %s",
            (book_id,)
        )
        logger.debug("Decremented available copies", book_id=book_id)

    def increment_available(self, book_id):
        """Increment available copies by 1."""
        self._cursor.execute(
            "UPDATE books SET available_copies = available_copies + 1 WHERE id = %s",
            (book_id,)
        )
        logger.debug("Incremented available copies", book_id=book_id)
