class BookDAO:
    """Data Access Object for Book entity."""

    def __init__(self, cursor):
        self._cursor = cursor

    def get_all(self, search=None):
        """Get all books, optionally filtered by search term."""
        if search:
            self._cursor.execute("""
                SELECT * FROM books 
                WHERE title ILIKE %s OR author ILIKE %s OR isbn ILIKE %s
                ORDER BY title
            """, (f'%{search}%', f'%{search}%', f'%{search}%'))
        else:
            self._cursor.execute("SELECT * FROM books ORDER BY title")
        return self._cursor.fetchall()

    def get_by_id(self, book_id):
        """Get a book by ID."""
        self._cursor.execute("SELECT * FROM books WHERE id = %s", (book_id,))
        return self._cursor.fetchone()

    def create(self, data):
        """Create a new book."""
        self._cursor.execute("""
            INSERT INTO books (title, author, isbn, publisher, publication_year, genre, total_copies, available_copies)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
            RETURNING *
        """, (
            data['title'], data['author'], data.get('isbn'),
            data.get('publisher'), data.get('publication_year'),
            data.get('genre'), data.get('total_copies', 1), data.get('total_copies', 1)
        ))
        return self._cursor.fetchone()

    def update(self, book_id, data):
        """Update a book."""
        # If total_copies is being updated, adjust available_copies accordingly
        if data.get('total_copies') is not None:
            # Get current book data
            self._cursor.execute("SELECT total_copies, available_copies FROM books WHERE id = %s", (book_id,))
            current = self._cursor.fetchone()
            if current:
                old_total = current['total_copies']
                new_total = data['total_copies']
                difference = new_total - old_total
                # Calculate new available copies
                new_available = current['available_copies'] + difference
                # Ensure available_copies doesn't go below 0
                if new_available < 0:
                    new_available = 0
                
                self._cursor.execute("""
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
                    RETURNING *
                """, (
                    data.get('title'), data.get('author'), data.get('isbn'),
                    data.get('publisher'), data.get('publication_year'),
                    data.get('genre'), new_total, new_available, book_id
                ))
                return self._cursor.fetchone()
        
        # If total_copies not being updated, use original logic
        self._cursor.execute("""
            UPDATE books SET
                title = COALESCE(%s, title),
                author = COALESCE(%s, author),
                isbn = COALESCE(%s, isbn),
                publisher = COALESCE(%s, publisher),
                publication_year = COALESCE(%s, publication_year),
                genre = COALESCE(%s, genre)
            WHERE id = %s
            RETURNING *
        """, (
            data.get('title'), data.get('author'), data.get('isbn'),
            data.get('publisher'), data.get('publication_year'),
            data.get('genre'), book_id
        ))
        return self._cursor.fetchone()

    def delete(self, book_id):
        """Delete a book."""
        self._cursor.execute("DELETE FROM books WHERE id = %s RETURNING id", (book_id,))
        return self._cursor.fetchone()

    def decrement_available(self, book_id):
        """Decrement available copies by 1."""
        self._cursor.execute(
            "UPDATE books SET available_copies = available_copies - 1 WHERE id = %s",
            (book_id,)
        )

    def increment_available(self, book_id):
        """Increment available copies by 1."""
        self._cursor.execute(
            "UPDATE books SET available_copies = available_copies + 1 WHERE id = %s",
            (book_id,)
        )
