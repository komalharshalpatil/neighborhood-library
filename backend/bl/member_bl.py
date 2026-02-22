from database import UnitOfWork, DatabaseConnectionError
from dao import MemberDAO, BorrowingDAO
import re


class MemberError(Exception):
    """Custom exception for member-related errors."""
    pass


class MemberBL:
    """Business Logic layer for Member operations. Contains validations and business rules."""

    def get_all_members(self, search=None):
        """Get all members with optional search."""
        try:
            with UnitOfWork() as uow:
                member_dao = MemberDAO(uow.cursor)
                return member_dao.get_all(search)
        except DatabaseConnectionError:
            raise
        except Exception as e:
            raise MemberError(f"Failed to fetch members: {str(e)}")

    def create_member(self, data):
        """Create a new member with validation."""
        # Validation
        if not data:
            raise ValueError("Member data is required")
        if not data.get('name') or not str(data.get('name', '')).strip():
            raise ValueError("Name is required")
        if not data.get('email') or not str(data.get('email', '')).strip():
            raise ValueError("Email is required")
        if not self._is_valid_email(data['email']):
            raise ValueError("Invalid email format")

        try:
            with UnitOfWork() as uow:
                member_dao = MemberDAO(uow.cursor)
                
                # Check for duplicate email
                existing = member_dao.get_by_email(data['email'].strip().lower())
                if existing:
                    raise ValueError("Email already exists")
                
                member = member_dao.create(data)
                uow.commit()
                return member
        except DatabaseConnectionError:
            raise
        except ValueError:
            raise
        except Exception as e:
            raise MemberError(f"Failed to create member: {str(e)}")

    def update_member(self, member_id, data):
        """Update a member with validation."""
        if not data:
            raise ValueError("Update data is required")
            
        try:
            member_id = int(member_id)
        except (ValueError, TypeError):
            raise ValueError("Invalid member ID")
            
        if data.get('email') and not self._is_valid_email(data['email']):
            raise ValueError("Invalid email format")

        try:
            with UnitOfWork() as uow:
                member_dao = MemberDAO(uow.cursor)
                
                # Check if member exists
                existing = member_dao.get_by_id(member_id)
                if not existing:
                    raise ValueError("Member not found")
                
                # Check for duplicate email if changing
                if data.get('email') and data['email'].strip().lower() != existing['email'].lower():
                    email_exists = member_dao.get_by_email(data['email'].strip().lower())
                    if email_exists:
                        raise ValueError("Email already exists")
                
                member = member_dao.update(member_id, data)
                uow.commit()
                return member
        except DatabaseConnectionError:
            raise
        except ValueError:
            raise
        except Exception as e:
            raise MemberError(f"Failed to update member: {str(e)}")

    def delete_member(self, member_id):
        """Delete a member."""
        try:
            member_id = int(member_id)
        except (ValueError, TypeError):
            raise ValueError("Invalid member ID")
            
        try:
            with UnitOfWork() as uow:
                member_dao = MemberDAO(uow.cursor)
                borrowing_dao = BorrowingDAO(uow.cursor)
                
                # Check if member exists
                existing = member_dao.get_by_id(member_id)
                if not existing:
                    raise ValueError("Member not found")
                
                # Check if member has active borrowings
                if borrowing_dao.has_active_borrowing_for_member(member_id):
                    raise MemberError("Cannot delete member. They have books currently borrowed.")
                
                result = member_dao.delete(member_id)
                uow.commit()
                return result
        except DatabaseConnectionError:
            raise
        except (ValueError, MemberError):
            raise
        except Exception as e:
            raise MemberError(f"Failed to delete member: {str(e)}")

    def can_delete_member(self, member_id):
        """Check if a member can be deleted (no active borrowings)."""
        try:
            member_id = int(member_id)
        except (ValueError, TypeError):
            raise ValueError("Invalid member ID")
            
        try:
            with UnitOfWork() as uow:
                member_dao = MemberDAO(uow.cursor)
                borrowing_dao = BorrowingDAO(uow.cursor)
                
                # Check if member exists
                existing = member_dao.get_by_id(member_id)
                if not existing:
                    raise ValueError("Member not found")
                
                has_borrowings = borrowing_dao.has_active_borrowing_for_member(member_id)
                return {
                    'can_delete': not has_borrowings,
                    'message': 'This member has books currently borrowed and cannot be deleted.' if has_borrowings else None
                }
        except DatabaseConnectionError:
            raise
        except ValueError:
            raise
        except Exception as e:
            raise MemberError(f"Failed to check delete status: {str(e)}")

    def _is_valid_email(self, email):
        """Validate email format."""
        if not email:
            return False
        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        return re.match(pattern, email.strip()) is not None
