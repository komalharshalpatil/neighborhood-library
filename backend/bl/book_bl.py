from database import UnitOfWork, DatabaseConnectionError
from dao import BookDAO, BorrowingDAO
from config import Config


class BookError(Exception):
    """Custom exception for book-related errors."""
    pass


class BookBL:
    """Business Logic layer for Book operations. Contains validations and business rules."""

    def get_all_books(self, search=None):
        """Get all books with optional search."""
        try:
            with UnitOfWork() as uow:
                book_dao = BookDAO(uow.cursor)
                return book_dao.get_all(search)
        except DatabaseConnectionError:
            raise
        except Exception as e:
            raise BookError(f"Failed to fetch books: {str(e)}")

    def create_book(self, data):
        """Create a new book with validation."""
        # Validation
        if not data:
            raise ValueError("Book data is required")
        if not data.get('title') or not str(data.get('title', '')).strip():
            raise ValueError("Title is required")
        if not data.get('author') or not str(data.get('author', '')).strip():
            raise ValueError("Author is required")
        
        total_copies = data.get('total_copies', Config.DEFAULT_TOTAL_COPIES)
        try:
            total_copies = int(total_copies)
        except (ValueError, TypeError):
            raise ValueError("Total copies must be a valid number")
            
        if total_copies < 1:
            raise ValueError("Total copies must be at least 1")
        if total_copies > Config.MAX_TOTAL_COPIES:
            raise ValueError(f"Total copies cannot exceed {Config.MAX_TOTAL_COPIES}")

        try:
            with UnitOfWork() as uow:
                book_dao = BookDAO(uow.cursor)
                book = book_dao.create(data)
                uow.commit()
                return book
        except DatabaseConnectionError:
            raise
        except ValueError:
            raise
        except Exception as e:
            raise BookError(f"Failed to create book: {str(e)}")

    def update_book(self, book_id, data):
        """Update a book with validation."""
        if not data:
            raise ValueError("Update data is required")
            
        try:
            book_id = int(book_id)
        except (ValueError, TypeError):
            raise ValueError("Invalid book ID")
            
        if data.get('total_copies') is not None:
            try:
                total_copies = int(data['total_copies'])
            except (ValueError, TypeError):
                raise ValueError("Total copies must be a valid number")
            if total_copies < 1:
                raise ValueError("Total copies must be at least 1")
            if total_copies > Config.MAX_TOTAL_COPIES:
                raise ValueError(f"Total copies cannot exceed {Config.MAX_TOTAL_COPIES}")

        try:
            with UnitOfWork() as uow:
                book_dao = BookDAO(uow.cursor)
                
                # Check if book exists
                existing = book_dao.get_by_id(book_id)
                if not existing:
                    raise ValueError("Book not found")
                
                # Validate that new total_copies is not less than currently borrowed
                if data.get('total_copies') is not None:
                    currently_borrowed = existing['total_copies'] - existing['available_copies']
                    if int(data['total_copies']) < currently_borrowed:
                        raise ValueError(f"Cannot reduce total copies below {currently_borrowed} (currently borrowed)")
                
                book = book_dao.update(book_id, data)
                uow.commit()
                return book
        except DatabaseConnectionError:
            raise
        except ValueError:
            raise
        except Exception as e:
            raise BookError(f"Failed to update book: {str(e)}")

    def delete_book(self, book_id):
        """Delete a book."""
        try:
            book_id = int(book_id)
        except (ValueError, TypeError):
            raise ValueError("Invalid book ID")
            
        try:
            with UnitOfWork() as uow:
                book_dao = BookDAO(uow.cursor)
                borrowing_dao = BorrowingDAO(uow.cursor)
                
                # Check if book exists
                existing = book_dao.get_by_id(book_id)
                if not existing:
                    raise ValueError("Book not found")
                
                # Check if book has active borrowings
                if borrowing_dao.has_active_borrowing_for_book(book_id):
                    raise BookError("Cannot delete book. It is currently borrowed by a member.")
                
                result = book_dao.delete(book_id)
                uow.commit()
                return result
        except DatabaseConnectionError:
            raise
        except (ValueError, BookError):
            raise
        except Exception as e:
            raise BookError(f"Failed to delete book: {str(e)}")

    def can_delete_book(self, book_id):
        """Check if a book can be deleted (no active borrowings)."""
        try:
            book_id = int(book_id)
        except (ValueError, TypeError):
            raise ValueError("Invalid book ID")
            
        try:
            with UnitOfWork() as uow:
                book_dao = BookDAO(uow.cursor)
                borrowing_dao = BorrowingDAO(uow.cursor)
                
                # Check if book exists
                existing = book_dao.get_by_id(book_id)
                if not existing:
                    raise ValueError("Book not found")
                
                has_borrowings = borrowing_dao.has_active_borrowing_for_book(book_id)
                return {
                    'can_delete': not has_borrowings,
                    'message': 'This book is currently borrowed and cannot be deleted.' if has_borrowings else None
                }
        except DatabaseConnectionError:
            raise
        except ValueError:
            raise
        except Exception as e:
            raise BookError(f"Failed to check delete status: {str(e)}")
