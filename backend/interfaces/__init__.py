"""Interface abstractions for DAO and BL layers."""
from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional


class IBookDAO(ABC):
    """Interface for Book Data Access Object."""
    
    @abstractmethod
    def get_all(self, search: Optional[str] = None, limit: int = 100, offset: int = 0) -> List[Dict[str, Any]]:
        pass
    
    @abstractmethod
    def get_by_id(self, book_id: int) -> Optional[Dict[str, Any]]:
        pass
    
    @abstractmethod
    def create(self, data: Dict[str, Any]) -> Dict[str, Any]:
        pass
    
    @abstractmethod
    def update(self, book_id: int, data: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        pass
    
    @abstractmethod
    def delete(self, book_id: int) -> Optional[Dict[str, Any]]:
        pass
    
    @abstractmethod
    def count(self, search: Optional[str] = None) -> int:
        pass


class IMemberDAO(ABC):
    """Interface for Member Data Access Object."""
    
    @abstractmethod
    def get_all(self, search: Optional[str] = None, limit: int = 100, offset: int = 0) -> List[Dict[str, Any]]:
        pass
    
    @abstractmethod
    def get_by_id(self, member_id: int) -> Optional[Dict[str, Any]]:
        pass
    
    @abstractmethod
    def get_by_email(self, email: str) -> Optional[Dict[str, Any]]:
        pass
    
    @abstractmethod
    def create(self, data: Dict[str, Any]) -> Dict[str, Any]:
        pass
    
    @abstractmethod
    def update(self, member_id: int, data: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        pass
    
    @abstractmethod
    def delete(self, member_id: int) -> Optional[Dict[str, Any]]:
        pass
    
    @abstractmethod
    def count(self, search: Optional[str] = None) -> int:
        pass


class IBorrowingDAO(ABC):
    """Interface for Borrowing Data Access Object."""
    
    @abstractmethod
    def create(self, data: Dict[str, Any]) -> Dict[str, Any]:
        pass
    
    @abstractmethod
    def update(self, borrowing_id: int, data: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        pass
    
    @abstractmethod
    def get_by_id(self, borrowing_id: int) -> Optional[Dict[str, Any]]:
        pass
    
    @abstractmethod
    def get_active_by_book_and_member(self, book_id: int, member_id: int) -> Optional[Dict[str, Any]]:
        pass
    
    @abstractmethod
    def get_all_borrowed(self, fine_per_day: float, limit: int = 100, offset: int = 0) -> List[Dict[str, Any]]:
        pass
    
    @abstractmethod
    def count_borrowed(self) -> int:
        pass


class IBookBL(ABC):
    """Interface for Book Business Logic."""
    
    @abstractmethod
    def get_all_books(self, search: Optional[str] = None, limit: int = 100, offset: int = 0) -> Dict[str, Any]:
        pass
    
    @abstractmethod
    def get_book_by_id(self, book_id: int) -> Optional[Dict[str, Any]]:
        pass
    
    @abstractmethod
    def create_book(self, data: Dict[str, Any]) -> Dict[str, Any]:
        pass
    
    @abstractmethod
    def update_book(self, book_id: int, data: Dict[str, Any]) -> Dict[str, Any]:
        pass
    
    @abstractmethod
    def delete_book(self, book_id: int) -> Dict[str, Any]:
        pass


class IMemberBL(ABC):
    """Interface for Member Business Logic."""
    
    @abstractmethod
    def get_all_members(self, search: Optional[str] = None, limit: int = 100, offset: int = 0) -> Dict[str, Any]:
        pass
    
    @abstractmethod
    def get_member_by_id(self, member_id: int) -> Optional[Dict[str, Any]]:
        pass
    
    @abstractmethod
    def create_member(self, data: Dict[str, Any]) -> Dict[str, Any]:
        pass
    
    @abstractmethod
    def update_member(self, member_id: int, data: Dict[str, Any]) -> Dict[str, Any]:
        pass
    
    @abstractmethod
    def delete_member(self, member_id: int) -> Dict[str, Any]:
        pass


class IBorrowingBL(ABC):
    """Interface for Borrowing Business Logic."""
    
    @abstractmethod
    def borrow_book(self, data: Dict[str, Any]) -> Dict[str, Any]:
        pass
    
    @abstractmethod
    def return_book(self, data: Dict[str, Any]) -> Dict[str, Any]:
        pass
    
    @abstractmethod
    def get_borrowed_books(self, limit: int = 100, offset: int = 0) -> Dict[str, Any]:
        pass
    
    @abstractmethod
    def get_borrowing_by_id(self, borrowing_id: int) -> Optional[Dict[str, Any]]:
        pass
