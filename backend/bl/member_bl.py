from typing import Optional, Dict, Any, Callable
from database import UnitOfWork, DatabaseConnectionError
from dao import MemberDAO, BorrowingDAO
from interfaces import IMemberBL, IMemberDAO
from logging_config import get_logger
import re

logger = get_logger(__name__)


class MemberError(Exception):
    """Custom exception for member-related errors."""
    pass


class MemberBL(IMemberBL):
    """Business Logic layer for Member operations.
    
    Supports dependency injection for DAO layer to enable testing.
    """

    def __init__(self, member_dao_factory: Callable = None, borrowing_dao_factory: Callable = None):
        """Initialize with optional DAO factories for dependency injection.
        
        Args:
            member_dao_factory: Factory function that takes cursor and returns IMemberDAO
            borrowing_dao_factory: Factory function that takes cursor and returns IBorrowingDAO
        """
        self._member_dao_factory = member_dao_factory or MemberDAO
        self._borrowing_dao_factory = borrowing_dao_factory or BorrowingDAO

    def get_all_members(self, search: Optional[str] = None, limit: int = 100, offset: int = 0) -> Dict[str, Any]:
        """Get all members with optional search and pagination."""
        try:
            with UnitOfWork() as uow:
                member_dao = self._member_dao_factory(uow.cursor)
                members = member_dao.get_all(search, limit, offset)
                total = member_dao.count(search)
                
                logger.info("Members fetched", count=len(members), total=total, search=search)
                return {
                    'data': members,
                    'pagination': {
                        'total': total,
                        'limit': limit,
                        'offset': offset,
                        'has_more': offset + len(members) < total
                    }
                }
        except DatabaseConnectionError:
            raise
        except Exception as e:
            logger.error("Failed to fetch members", error=str(e))
            raise MemberError(f"Failed to fetch members: {str(e)}")

    def get_member_by_id(self, member_id: int) -> Optional[Dict[str, Any]]:
        """Get a single member by ID."""
        try:
            member_id = int(member_id)
        except (ValueError, TypeError):
            raise ValueError("Invalid member ID")
        
        try:
            with UnitOfWork() as uow:
                member_dao = self._member_dao_factory(uow.cursor)
                member = member_dao.get_by_id(member_id)
                if not member:
                    logger.warning("Member not found", member_id=member_id)
                    return None
                return dict(member)
        except DatabaseConnectionError:
            raise
        except ValueError:
            raise
        except Exception as e:
            logger.error("Failed to fetch member", member_id=member_id, error=str(e))
            raise MemberError(f"Failed to fetch member: {str(e)}")

    def create_member(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Create a new member with validation."""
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
                member_dao = self._member_dao_factory(uow.cursor)
                
                existing = member_dao.get_by_email(data['email'].strip().lower())
                if existing:
                    raise ValueError("Email already exists")
                
                member = member_dao.create(data)
                uow.commit()
                logger.info("Member created successfully", member_id=member['id'], email=data['email'])
                return dict(member)
        except DatabaseConnectionError:
            raise
        except ValueError:
            raise
        except Exception as e:
            logger.error("Failed to create member", error=str(e))
            raise MemberError(f"Failed to create member: {str(e)}")

    def update_member(self, member_id: int, data: Dict[str, Any]) -> Dict[str, Any]:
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
                member_dao = self._member_dao_factory(uow.cursor)
                
                existing = member_dao.get_by_id(member_id)
                if not existing:
                    raise ValueError("Member not found")
                
                if data.get('email') and data['email'].strip().lower() != existing['email'].lower():
                    email_exists = member_dao.get_by_email(data['email'].strip().lower())
                    if email_exists:
                        raise ValueError("Email already exists")
                
                member = member_dao.update(member_id, data)
                uow.commit()
                logger.info("Member updated successfully", member_id=member_id)
                return dict(member)
        except DatabaseConnectionError:
            raise
        except ValueError:
            raise
        except Exception as e:
            logger.error("Failed to update member", member_id=member_id, error=str(e))
            raise MemberError(f"Failed to update member: {str(e)}")

    def delete_member(self, member_id: int) -> Dict[str, Any]:
        """Delete a member."""
        try:
            member_id = int(member_id)
        except (ValueError, TypeError):
            raise ValueError("Invalid member ID")
            
        try:
            with UnitOfWork() as uow:
                member_dao = self._member_dao_factory(uow.cursor)
                borrowing_dao = self._borrowing_dao_factory(uow.cursor)
                
                existing = member_dao.get_by_id(member_id)
                if not existing:
                    raise ValueError("Member not found")
                
                if borrowing_dao.has_active_borrowing_for_member(member_id):
                    raise MemberError("Cannot delete member. They have books currently borrowed.")
                
                result = member_dao.delete(member_id)
                uow.commit()
                logger.info("Member deleted successfully", member_id=member_id)
                return dict(result)
        except DatabaseConnectionError:
            raise
        except (ValueError, MemberError):
            raise
        except Exception as e:
            logger.error("Failed to delete member", member_id=member_id, error=str(e))
            raise MemberError(f"Failed to delete member: {str(e)}")

    def can_delete_member(self, member_id: int) -> Dict[str, Any]:
        """Check if a member can be deleted (no active borrowings)."""
        try:
            member_id = int(member_id)
        except (ValueError, TypeError):
            raise ValueError("Invalid member ID")
            
        try:
            with UnitOfWork() as uow:
                member_dao = self._member_dao_factory(uow.cursor)
                borrowing_dao = self._borrowing_dao_factory(uow.cursor)
                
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
            logger.error("Failed to check delete status", member_id=member_id, error=str(e))
            raise MemberError(f"Failed to check delete status: {str(e)}")

    def _is_valid_email(self, email: str) -> bool:
        """Validate email format."""
        if not email:
            return False
        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        return re.match(pattern, email.strip()) is not None
