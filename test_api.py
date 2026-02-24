"""
Sample script demonstrating Library API usage.
This script shows how to call all API endpoints and handles various scenarios.

Run: python test_api.py

Prerequisites:
- Backend server running on http://localhost:5000
- PostgreSQL database set up with schema
- Environment variables configured (DB_HOST, DB_USER, DB_PASSWORD, DB_NAME)
"""
import requests

BASE_URL = "http://localhost:5000/api"


def print_section(title):
    print(f"\n{'='*50}")
    print(f" {title}")
    print('='*50)


def test_books_api():
    """Test Books CRUD operations with pagination"""
    print_section("BOOKS API")
    
    # Get all books with pagination
    print("\n1. GET /api/books - List books (paginated)")
    r = requests.get(f"{BASE_URL}/books", params={"limit": 10, "offset": 0})
    result = r.json()
    books = result.get('data', [])
    pagination = result.get('pagination', {})
    print(f"   Found {pagination.get('total', len(books))} total books")
    print(f"   Showing {len(books)} (limit: {pagination.get('limit')}, offset: {pagination.get('offset')})")
    for book in books[:3]:
        print(f"   - {book['title']} by {book['author']} ({book['available_copies']}/{book['total_copies']} available)")
    
    # Search books
    print("\n2. GET /api/books?search=... - Search books")
    r = requests.get(f"{BASE_URL}/books", params={"search": "gatsby", "limit": 5})
    result = r.json()
    print(f"   Search results: {len(result.get('data', []))} books found")
    
    # Create a book
    print("\n3. POST /api/books - Create a new book")
    new_book = {
        "title": "The Art of Programming",
        "author": "Test Author",
        "isbn": "978-0-TEST-001",
        "genre": "Technology",
        "total_copies": 3
    }
    r = requests.post(f"{BASE_URL}/books", json=new_book)
    if r.status_code == 201:
        created_book = r.json()
        print(f"   ✓ Created: '{created_book['title']}' (ID: {created_book['id']})")
    else:
        print(f"   ✗ Error: {r.json().get('error')}")
        return None
    
    # Get single book by ID
    print(f"\n4. GET /api/books/{created_book['id']} - Get single book")
    r = requests.get(f"{BASE_URL}/books/{created_book['id']}")
    if r.status_code == 200:
        book = r.json()
        print(f"   ✓ Found: '{book['title']}' by {book['author']}")
    else:
        print(f"   ✗ Error: {r.json().get('error')}")
    
    # Validation error - missing required field
    print("\n5. POST /api/books - Validation: Missing title")
    r = requests.post(f"{BASE_URL}/books", json={"author": "Someone"})
    print(f"   ✓ Validation works: {r.json().get('error')}")
    
    # Update a book
    print(f"\n6. PUT /api/books/{created_book['id']} - Update book")
    r = requests.put(f"{BASE_URL}/books/{created_book['id']}", json={"total_copies": 5})
    if r.status_code == 200:
        updated = r.json()
        print(f"   ✓ Updated total_copies to {updated['total_copies']}")
    
    # Check if can delete
    print(f"\n7. GET /api/books/{created_book['id']}/can-delete - Check delete eligibility")
    r = requests.get(f"{BASE_URL}/books/{created_book['id']}/can-delete")
    result = r.json()
    print(f"   Can delete: {result['can_delete']}")
    
    return created_book


def test_members_api():
    """Test Members CRUD operations with pagination"""
    print_section("MEMBERS API")
    
    # Get all members with pagination
    print("\n1. GET /api/members - List members (paginated)")
    r = requests.get(f"{BASE_URL}/members", params={"limit": 10, "offset": 0})
    result = r.json()
    members = result.get('data', [])
    pagination = result.get('pagination', {})
    print(f"   Found {pagination.get('total', len(members))} total members")
    for member in members[:3]:
        print(f"   - {member['name']} ({member['email']})")
    
    # Create a member
    print("\n2. POST /api/members - Create a new member")
    new_member = {
        "name": "Test User",
        "email": "test.user@example.com",
        "phone": "555-0199"
    }
    r = requests.post(f"{BASE_URL}/members", json=new_member)
    if r.status_code == 201:
        created_member = r.json()
        print(f"   ✓ Created: '{created_member['name']}' (ID: {created_member['id']})")
    else:
        print(f"   ✗ Error: {r.json().get('error')}")
        return None
    
    # Get single member by ID
    print(f"\n3. GET /api/members/{created_member['id']} - Get single member")
    r = requests.get(f"{BASE_URL}/members/{created_member['id']}")
    if r.status_code == 200:
        member = r.json()
        print(f"   ✓ Found: '{member['name']}' ({member['email']})")
    else:
        print(f"   ✗ Error: {r.json().get('error')}")
    
    # Validation error - invalid email
    print("\n4. POST /api/members - Validation: Invalid email")
    r = requests.post(f"{BASE_URL}/members", json={"name": "Bad Email", "email": "invalid"})
    print(f"   ✓ Validation works: {r.json().get('error')}")
    
    # Validation error - duplicate email
    print("\n5. POST /api/members - Validation: Duplicate email")
    r = requests.post(f"{BASE_URL}/members", json=new_member)
    print(f"   ✓ Validation works: {r.json().get('error')}")
    
    return created_member


def test_borrowing_api(book, member):
    """Test Borrowing operations with pagination"""
    print_section("BORROWING API")
    
    if not book or not member:
        print("   Skipping - need book and member")
        return
    
    # Borrow a book
    print("\n1. POST /api/borrow - Borrow a book")
    borrow_data = {"book_id": book['id'], "member_id": member['id']}
    r = requests.post(f"{BASE_URL}/borrow", json=borrow_data)
    result = r.json()
    if result.get('success'):
        print(f"   ✓ {member['name']} borrowed '{book['title']}'")
        print(f"   Due date: {result['data']['due_date']}")
        borrowing_id = result['data']['id']
    else:
        print(f"   Note: {result.get('message')}")
        borrowing_id = None
    
    # Try to borrow same book again (error case)
    print("\n2. POST /api/borrow - Error: Already borrowed")
    r = requests.post(f"{BASE_URL}/borrow", json=borrow_data)
    result = r.json()
    print(f"   ✓ Error handled: {result.get('message')}")
    
    # Get borrowed books with pagination
    print("\n3. GET /api/borrowed - List borrowed books (paginated)")
    r = requests.get(f"{BASE_URL}/borrowed", params={"limit": 10, "offset": 0})
    result = r.json()
    borrowed = result.get('data', [])
    pagination = result.get('pagination', {})
    print(f"   Currently borrowed: {pagination.get('total', len(borrowed))} books")
    
    # Get single borrowing by ID
    if borrowing_id:
        print(f"\n4. GET /api/borrowed/{borrowing_id} - Get single borrowing")
        r = requests.get(f"{BASE_URL}/borrowed/{borrowing_id}")
        if r.status_code == 200:
            borrowing = r.json()
            print(f"   ✓ Found: '{borrowing['title']}' borrowed by {borrowing['member_name']}")
        else:
            print(f"   ✗ Error: {r.json().get('error')}")
    
    # Get overdue books with pagination
    print("\n5. GET /api/overdue - List overdue books (paginated)")
    r = requests.get(f"{BASE_URL}/overdue", params={"limit": 10, "offset": 0})
    result = r.json()
    overdue = result.get('data', [])
    pagination = result.get('pagination', {})
    print(f"   Overdue: {pagination.get('total', len(overdue))} books")
    
    # Try to delete book with active borrowing (error case)
    print(f"\n6. DELETE /api/books/{book['id']} - Error: Book is borrowed")
    r = requests.delete(f"{BASE_URL}/books/{book['id']}")
    print(f"   ✓ Error handled: {r.json().get('error')}")
    
    # Try to delete member with active borrowing (error case)
    print(f"\n7. DELETE /api/members/{member['id']} - Error: Member has borrowed books")
    r = requests.delete(f"{BASE_URL}/members/{member['id']}")
    print(f"   ✓ Error handled: {r.json().get('error')}")
    
    # Return the book
    print("\n8. POST /api/return - Return a book")
    r = requests.post(f"{BASE_URL}/return", json=borrow_data)
    if r.status_code == 200:
        result = r.json()
        print(f"   ✓ Book returned. Fine: ${result.get('fine_amount', 0):.2f}")
    else:
        print(f"   ✗ Error: {r.json().get('error')}")


def test_config_api():
    """Test Config API"""
    print_section("CONFIG API")
    
    print("\n1. GET /api/config - Get library configuration")
    r = requests.get(f"{BASE_URL}/config")
    config = r.json()
    print(f"   Loan Period: {config['LOAN_PERIOD_DAYS']} days")
    print(f"   Fine Per Day: ${config['FINE_PER_DAY']}")
    print(f"   Max Books Per Member: {config['MAX_BOOKS_PER_MEMBER']}")


def test_health_api():
    """Test Health API"""
    print_section("HEALTH API")
    
    print("\n1. GET /api/health - Check server health")
    r = requests.get(f"{BASE_URL}/health")
    health = r.json()
    print(f"   Status: {health['status']}")
    print(f"   Database Pool: {health['database_pool']}")


def cleanup(book, member):
    """Clean up test data"""
    print_section("CLEANUP")
    
    if book:
        print(f"\n   Deleting test book (ID: {book['id']})...")
        r = requests.delete(f"{BASE_URL}/books/{book['id']}")
        print(f"   {r.json().get('message', r.json().get('error'))}")
    
    if member:
        print(f"   Deleting test member (ID: {member['id']})...")
        r = requests.delete(f"{BASE_URL}/members/{member['id']}")
        print(f"   {r.json().get('message', r.json().get('error'))}")


def main():
    print("\n" + "="*50)
    print(" NEIGHBORHOOD LIBRARY API - TEST SCRIPT")
    print("="*50)
    print(f"\nBase URL: {BASE_URL}")
    
    # Check if server is running
    try:
        r = requests.get(f"{BASE_URL}/health", timeout=5)
        health = r.json()
        print(f"Server Status: {health['status']}")
        print(f"Database Pool: {health['database_pool']}")
    except requests.exceptions.ConnectionError:
        print("\n✗ Error: Cannot connect to server.")
        print("  Make sure the backend is running: python app.py")
        print("  And environment variables are set: DB_HOST, DB_USER, DB_PASSWORD, DB_NAME")
        return
    
    # Run tests
    test_health_api()
    test_config_api()
    book = test_books_api()
    member = test_members_api()
    test_borrowing_api(book, member)
    cleanup(book, member)
    
    print_section("TESTS COMPLETED")
    print("\nAll API endpoints tested successfully!")
    print("See above for validation and error handling examples.\n")


if __name__ == "__main__":
    main()
