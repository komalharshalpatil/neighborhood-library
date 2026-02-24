from datetime import datetime, timedelta
from typing import Optional, Dict, Any, Callable
from database import UnitOfWork, DatabaseConnectionError
from dao import BookDAO, MemberDAO, BorrowingDAO
from interfaces import IBorrowingBL
from config import Config
from logging_config import get_logger

logger = get_logger(__name__)


class BorrowingError(Exception):
    """Custom exception for borrowing-related errors."""
    pass


class BorrowingBL(IBorrowingBL):
    """Business Logic layer for Borrowing operations.
    
    Supports dependency injection for DAO layer to enable testing.
    """

    def __init__(self, book_dao_factory: Callable = None, 
                 member_dao_factory: Callable = None,
                 borrowing_dao_factory: Callable = None):
        """Initialize with optional DAO factories for dependency injection.
        
        Args:
            book_dao_factory: Factory function that takes cursor and returns IBookDAO
            member_dao_factory: Factory function that takes cursor and returns IMemberDAO
            borrowing_dao_factory: Factory function that takes cursor and returns IBorrowingDAO
        """
        self._book_dao_factory = book_dao_factory or BookDAO
        self._member_dao_factory = member_dao_factory or MemberDAO
        self._borrowing_dao_factory = borrowing_dao_factory or BorrowingDAO

    def borrow_book(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Process a book borrowing with all business validations."""
        if not data:
            raise ValueError("Request data is required")
        if not data.get('book_id'):
            raise ValueError("book_id is required")
        if not data.get('member_id'):
            raise ValueError("member_id is required")
        
        try:
            book_id = int(data['book_id'])
            member_id = int(data['member_id'])
        except (ValueError, TypeError):
            raise ValueError("book_id and member_id must be valid integers")

        try:
            with UnitOfWork() as uow:
                book_dao = self._book_dao_factory(uow.cursor)
                member_dao = self._member_dao_factory(uow.cursor)
                borrowing_dao = self._borrowing_dao_factory(uow.cursor)

                book = book_dao.get_by_id(book_id)
                if not book:
                    raise ValueError("Book not found")
                if book['available_copies'] <= 0:
                    raise BorrowingError("No copies available for borrowing")

                member = member_dao.get_by_id(member_id)
                if not member:
                    raise ValueError("Member not found")
                if not member['is_active']:
                    raise BorrowingError("Member account is not active")

                existing = borrowing_dao.get_active_by_book_and_member(book_id, member_id)
                if existing:
                    raise BorrowingError("Member already has this book borrowed")

                current_borrowed_count = borrowing_dao.count_active_borrowings_for_member(member_id)
                if current_borrowed_count >= Config.MAX_BOOKS_PER_MEMBER:
                    raise BorrowingError(f"Member has reached the maximum limit of {Config.MAX_BOOKS_PER_MEMBER} borrowed books")

                loan_days = data.get('loan_days', Config.LOAN_PERIOD_DAYS)
                due_date = datetime.now() + timedelta(days=loan_days)

                borrowing_data = {
                    'book_id': book_id,
                    'member_id': member_id,
                    'due_date': due_date,
                    'notes': data.get('notes')
                }
                borrowing = borrowing_dao.create(borrowing_data)
                book_dao.decrement_available(book_id)

                uow.commit()
                logger.info("Book borrowed successfully", 
                           borrowing_id=borrowing['id'], book_id=book_id, member_id=member_id)
                return dict(borrowing)
        except (ValueError, BorrowingError):
            raise
        except DatabaseConnectionError:
            raise
        except Exception as e:
            logger.error("Failed to process borrowing", error=str(e))
            raise BorrowingError(f"Failed to process borrowing: {str(e)}")

    def return_book(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Process a book return with fine calculation.
        
        Fine calculation uses proper day arithmetic:
        - Only full days overdue are counted
        - Partial days are not charged
        """
        if not data:
            raise ValueError("Request data is required")
        if not data.get('book_id'):
            raise ValueError("book_id is required")
        if not data.get('member_id'):
            raise ValueError("member_id is required")

        try:
            book_id = int(data['book_id'])
            member_id = int(data['member_id'])
        except (ValueError, TypeError):
            raise ValueError("book_id and member_id must be valid integers")

        try:
            with UnitOfWork() as uow:
                book_dao = self._book_dao_factory(uow.cursor)
                borrowing_dao = self._borrowing_dao_factory(uow.cursor)

                borrowing = borrowing_dao.get_active_by_book_and_member(book_id, member_id)
                if not borrowing:
                    raise BorrowingError("No active borrowing found for this book and member")

                now = datetime.now()
                fine = 0.0
                due_date = borrowing['due_date']
                
                if now > due_date:
                    # Calculate full days overdue using total_seconds for accuracy
                    overdue_seconds = (now - due_date).total_seconds()
                    days_overdue = int(overdue_seconds // 86400)  # 86400 seconds per day
                    fine = max(0, days_overdue) * Config.FINE_PER_DAY
                    logger.info("Fine calculated", days_overdue=days_overdue, fine=fine)

                update_data = {
                    'status': 'returned',
                    'return_date': now,
                    'fine_amount': fine
                }
                updated = borrowing_dao.update(borrowing['id'], update_data)
                book_dao.increment_available(book_id)

                uow.commit()
                logger.info("Book returned successfully", 
                           borrowing_id=borrowing['id'], book_id=book_id, fine=fine)
                return dict(updated)
        except (ValueError, BorrowingError):
            raise
        except DatabaseConnectionError:
            raise
        except Exception as e:
            logger.error("Failed to process return", error=str(e))
            raise BorrowingError(f"Failed to process return: {str(e)}")

    def get_borrowed_books(self, limit: int = 100, offset: int = 0) -> Dict[str, Any]:
        """Get all currently borrowed books with pagination."""
        try:
            with UnitOfWork() as uow:
                borrowing_dao = self._borrowing_dao_factory(uow.cursor)
                borrowed = borrowing_dao.get_all_borrowed(Config.FINE_PER_DAY, limit, offset)
                total = borrowing_dao.count_borrowed()
                
                logger.info("Borrowed books fetched", count=len(borrowed), total=total)
                return {
                    'data': borrowed,
                    'pagination': {
                        'total': total,
                        'limit': limit,
                        'offset': offset,
                        'has_more': offset + len(borrowed) < total
                    }
                }
        except DatabaseConnectionError:
            raise
        except Exception as e:
            logger.error("Failed to fetch borrowed books", error=str(e))
            raise BorrowingError(f"Failed to fetch borrowed books: {str(e)}")

    def get_overdue_books(self, limit: int = 100, offset: int = 0) -> Dict[str, Any]:
        """Get all overdue books with calculated fines and pagination."""
        try:
            with UnitOfWork() as uow:
                borrowing_dao = self._borrowing_dao_factory(uow.cursor)
                overdue = borrowing_dao.get_overdue(Config.FINE_PER_DAY, limit, offset)
                total = borrowing_dao.count_overdue()
                
                logger.info("Overdue books fetched", count=len(overdue), total=total)
                return {
                    'data': overdue,
                    'pagination': {
                        'total': total,
                        'limit': limit,
                        'offset': offset,
                        'has_more': offset + len(overdue) < total
                    }
                }
        except DatabaseConnectionError:
            raise
        except Exception as e:
            logger.error("Failed to fetch overdue books", error=str(e))
            raise BorrowingError(f"Failed to fetch overdue books: {str(e)}")

    def get_borrowing_by_id(self, borrowing_id: int) -> Optional[Dict[str, Any]]:
        """Get a single borrowing record by ID."""
        try:
            borrowing_id = int(borrowing_id)
        except (ValueError, TypeError):
            raise ValueError("Invalid borrowing ID")
        
        try:
            with UnitOfWork() as uow:
                borrowing_dao = self._borrowing_dao_factory(uow.cursor)
                borrowing = borrowing_dao.get_by_id(borrowing_id)
                if not borrowing:
                    logger.warning("Borrowing not found", borrowing_id=borrowing_id)
                    return None
                return dict(borrowing)
        except DatabaseConnectionError:
            raise
        except ValueError:
            raise
        except Exception as e:
            logger.error("Failed to fetch borrowing", borrowing_id=borrowing_id, error=str(e))
            raise BorrowingError(f"Failed to fetch borrowing: {str(e)}")
