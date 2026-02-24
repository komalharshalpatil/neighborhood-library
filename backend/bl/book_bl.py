from typing import Optional, Dict, Any, Callable
from database import UnitOfWork, DatabaseConnectionError
from dao import BookDAO, BorrowingDAO
from interfaces import IBookBL, IBookDAO
from config import Config
from logging_config import get_logger

logger = get_logger(__name__)


class BookError(Exception):
    """Custom exception for book-related errors."""
    pass


class BookBL(IBookBL):
    """Business Logic layer for Book operations.
    
    Supports dependency injection for DAO layer to enable testing.
    """

    def __init__(self, book_dao_factory: Callable = None, borrowing_dao_factory: Callable = None):
        """Initialize with optional DAO factories for dependency injection.
        
        Args:
            book_dao_factory: Factory function that takes cursor and returns IBookDAO
            borrowing_dao_factory: Factory function that takes cursor and returns IBorrowingDAO
        """
        self._book_dao_factory = book_dao_factory or BookDAO
        self._borrowing_dao_factory = borrowing_dao_factory or BorrowingDAO

    def get_all_books(self, search: Optional[str] = None, limit: int = 100, offset: int = 0) -> Dict[str, Any]:
        """Get all books with optional search and pagination."""
        try:
            with UnitOfWork() as uow:
                book_dao = self._book_dao_factory(uow.cursor)
                books = book_dao.get_all(search, limit, offset)
                total = book_dao.count(search)
                
                logger.info("Books fetched", count=len(books), total=total, search=search)
                return {
                    'data': books,
                    'pagination': {
                        'total': total,
                        'limit': limit,
                        'offset': offset,
                        'has_more': offset + len(books) < total
                    }
                }
        except DatabaseConnectionError:
            raise
        except Exception as e:
            logger.error("Failed to fetch books", error=str(e))
            raise BookError(f"Failed to fetch books: {str(e)}")

    def get_book_by_id(self, book_id: int) -> Optional[Dict[str, Any]]:
        """Get a single book by ID."""
        try:
            book_id = int(book_id)
        except (ValueError, TypeError):
            raise ValueError("Invalid book ID")
        
        try:
            with UnitOfWork() as uow:
                book_dao = self._book_dao_factory(uow.cursor)
                book = book_dao.get_by_id(book_id)
                if not book:
                    logger.warning("Book not found", book_id=book_id)
                    return None
                return dict(book)
        except DatabaseConnectionError:
            raise
        except ValueError:
            raise
        except Exception as e:
            logger.error("Failed to fetch book", book_id=book_id, error=str(e))
            raise BookError(f"Failed to fetch book: {str(e)}")

    def create_book(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Create a new book with validation."""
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
                book_dao = self._book_dao_factory(uow.cursor)
                book = book_dao.create(data)
                uow.commit()
                logger.info("Book created successfully", book_id=book['id'], title=data['title'])
                return dict(book)
        except DatabaseConnectionError:
            raise
        except ValueError:
            raise
        except Exception as e:
            logger.error("Failed to create book", error=str(e))
            raise BookError(f"Failed to create book: {str(e)}")

    def update_book(self, book_id: int, data: Dict[str, Any]) -> Dict[str, Any]:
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
                book_dao = self._book_dao_factory(uow.cursor)
                
                existing = book_dao.get_by_id(book_id)
                if not existing:
                    raise ValueError("Book not found")
                
                if data.get('total_copies') is not None:
                    currently_borrowed = existing['total_copies'] - existing['available_copies']
                    if int(data['total_copies']) < currently_borrowed:
                        raise ValueError(f"Cannot reduce total copies below {currently_borrowed} (currently borrowed)")
                
                book = book_dao.update(book_id, data)
                uow.commit()
                logger.info("Book updated successfully", book_id=book_id)
                return dict(book)
        except DatabaseConnectionError:
            raise
        except ValueError:
            raise
        except Exception as e:
            logger.error("Failed to update book", book_id=book_id, error=str(e))
            raise BookError(f"Failed to update book: {str(e)}")

    def delete_book(self, book_id: int) -> Dict[str, Any]:
        """Delete a book."""
        try:
            book_id = int(book_id)
        except (ValueError, TypeError):
            raise ValueError("Invalid book ID")
            
        try:
            with UnitOfWork() as uow:
                book_dao = self._book_dao_factory(uow.cursor)
                borrowing_dao = self._borrowing_dao_factory(uow.cursor)
                
                existing = book_dao.get_by_id(book_id)
                if not existing:
                    raise ValueError("Book not found")
                
                if borrowing_dao.has_active_borrowing_for_book(book_id):
                    raise BookError("Cannot delete book. It is currently borrowed by a member.")
                
                result = book_dao.delete(book_id)
                uow.commit()
                logger.info("Book deleted successfully", book_id=book_id)
                return dict(result)
        except DatabaseConnectionError:
            raise
        except (ValueError, BookError):
            raise
        except Exception as e:
            logger.error("Failed to delete book", book_id=book_id, error=str(e))
            raise BookError(f"Failed to delete book: {str(e)}")

    def can_delete_book(self, book_id: int) -> Dict[str, Any]:
        """Check if a book can be deleted (no active borrowings)."""
        try:
            book_id = int(book_id)
        except (ValueError, TypeError):
            raise ValueError("Invalid book ID")
            
        try:
            with UnitOfWork() as uow:
                book_dao = self._book_dao_factory(uow.cursor)
                borrowing_dao = self._borrowing_dao_factory(uow.cursor)
                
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
            logger.error("Failed to check delete status", book_id=book_id, error=str(e))
            raise BookError(f"Failed to check delete status: {str(e)}")
