from datetime import datetime, timedelta
from database import UnitOfWork, DatabaseConnectionError
from dao import BookDAO, MemberDAO, BorrowingDAO
from config import Config


class BorrowingError(Exception):
    """Custom exception for borrowing-related errors."""
    pass


class BorrowingBL:
    """Business Logic layer for Borrowing operations. Contains validations and business rules."""

    def borrow_book(self, data):
        """
        Process a book borrowing with all business validations.
        Uses Unit of Work to ensure transaction consistency.
        
        Raises:
            ValueError: For validation errors
            BorrowingError: For business rule violations
            DatabaseConnectionError: For database errors
        """
        # Input validation
        if not data:
            raise ValueError("Request data is required")
        if not data.get('book_id'):
            raise ValueError("book_id is required")
        if not data.get('member_id'):
            raise ValueError("member_id is required")
        
        # Validate IDs are integers
        try:
            book_id = int(data['book_id'])
            member_id = int(data['member_id'])
        except (ValueError, TypeError):
            raise ValueError("book_id and member_id must be valid integers")

        try:
            with UnitOfWork() as uow:
                book_dao = BookDAO(uow.cursor)
                member_dao = MemberDAO(uow.cursor)
                borrowing_dao = BorrowingDAO(uow.cursor)

                # Validate book exists and is available
                book = book_dao.get_by_id(book_id)
                if not book:
                    raise ValueError("Book not found")
                if book['available_copies'] <= 0:
                    raise BorrowingError("No copies available for borrowing")

                # Validate member exists and is active
                member = member_dao.get_by_id(member_id)
                if not member:
                    raise ValueError("Member not found")
                if not member['is_active']:
                    raise BorrowingError("Member account is not active")

                # Check if member already has this book
                existing = borrowing_dao.get_active_by_book_and_member(book_id, member_id)
                if existing:
                    raise BorrowingError("Member already has this book borrowed")

                # Check if member has reached maximum books limit
                current_borrowed_count = borrowing_dao.count_active_borrowings_for_member(member_id)
                if current_borrowed_count >= Config.MAX_BOOKS_PER_MEMBER:
                    raise BorrowingError(f"Member has reached the maximum limit of {Config.MAX_BOOKS_PER_MEMBER} borrowed books")

                # Calculate due date with current time
                loan_days = data.get('loan_days', Config.LOAN_PERIOD_DAYS)
                due_date = datetime.now() + timedelta(days=loan_days)

                # Create borrowing record
                borrowing_data = {
                    'book_id': book_id,
                    'member_id': member_id,
                    'due_date': due_date,
                    'notes': data.get('notes')
                }
                borrowing = borrowing_dao.create(borrowing_data)

                # Decrement available copies
                book_dao.decrement_available(book_id)

                uow.commit()
                return borrowing
        except (ValueError, BorrowingError):
            raise
        except DatabaseConnectionError:
            raise
        except Exception as e:
            raise BorrowingError(f"Failed to process borrowing: {str(e)}")

    def return_book(self, data):
        """
        Process a book return with fine calculation.
        Uses Unit of Work to ensure transaction consistency.
        
        Raises:
            ValueError: For validation errors
            BorrowingError: For business rule violations
            DatabaseConnectionError: For database errors
        """
        # Input validation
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
                book_dao = BookDAO(uow.cursor)
                borrowing_dao = BorrowingDAO(uow.cursor)

                # Find active borrowing
                borrowing = borrowing_dao.get_active_by_book_and_member(book_id, member_id)
                if not borrowing:
                    raise BorrowingError("No active borrowing found for this book and member")

                # Calculate fine if overdue
                now = datetime.now()
                fine = 0.0
                due_date = borrowing['due_date']
                if now > due_date:
                    days_overdue = (now - due_date).days
                    fine = days_overdue * Config.FINE_PER_DAY

                # Update borrowing record
                update_data = {
                    'status': 'returned',
                    'return_date': now,
                    'fine_amount': fine
                }
                updated = borrowing_dao.update(borrowing['id'], update_data)

                # Increment available copies
                book_dao.increment_available(book_id)

                uow.commit()
                return updated
        except (ValueError, BorrowingError):
            raise
        except DatabaseConnectionError:
            raise
        except Exception as e:
            raise BorrowingError(f"Failed to process return: {str(e)}")

    def get_borrowed_books(self):
        """Get all currently borrowed books."""
        try:
            with UnitOfWork() as uow:
                borrowing_dao = BorrowingDAO(uow.cursor)
                return borrowing_dao.get_all_borrowed(Config.FINE_PER_DAY)
        except DatabaseConnectionError:
            raise
        except Exception as e:
            raise BorrowingError(f"Failed to fetch borrowed books: {str(e)}")

    def get_overdue_books(self):
        """Get all overdue books with calculated fines."""
        try:
            with UnitOfWork() as uow:
                borrowing_dao = BorrowingDAO(uow.cursor)
                return borrowing_dao.get_overdue(Config.FINE_PER_DAY)
        except DatabaseConnectionError:
            raise
        except Exception as e:
            raise BorrowingError(f"Failed to fetch overdue books: {str(e)}")
