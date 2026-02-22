# Neighborhood Library Service

A full-stack application for managing a small neighborhood library's members, books, and lending operations.

## Tech Stack

- **Backend**: Python (Flask) with REST API - Clean Layered Architecture
- **Frontend**: React.js (Next.js) with TypeScript
- **Database**: PostgreSQL

## Architecture

```
Backend Architecture (Clean Layered):
├── Controllers    → Handle HTTP requests/responses only
├── Business Logic → Validations, business rules, transactions
├── DAO Layer      → Database CRUD operations only
└── Database       → Singleton connection, Unit of Work pattern
```

## Project Structure

```
neighborhood-library/
├── backend/
│   ├── app.py              # Flask app entry point
│   ├── app_config.json     # Application configuration
│   ├── config.py           # Config loader
│   ├── controllers/        # HTTP route handlers
│   ├── bl/                 # Business logic layer
│   ├── dao/                # Data access objects
│   └── database/           # Connection & Unit of Work
├── frontend/
│   └── src/
│       ├── app/            # Next.js pages & styles
│       └── lib/            # API client
├── database/
│   └── schema.sql          # Database schema
├── test_api.py             # API test script
└── docker-compose.yml
```

## Quick Start

### Using Docker
```bash
docker-compose up --build
```
- Frontend: http://localhost:3000
- Backend API: http://localhost:5000

### Manual Setup

1. **Database**: Set up PostgreSQL and run `database/schema.sql`

2. **Backend**:
```bash
cd backend
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
# Configure app_config.json with your database connection
python app.py
```

3. **Frontend**:
```bash
cd frontend
npm install
npm run dev
```

## Configuration

Edit `backend/app_config.json`:
```json
{
  "database": {
    "CONNECTION_STRING": "localhost,postgres,password,library_db"
  },
  "library_settings": {
    "LOAN_PERIOD_DAYS": 14,
    "FINE_PER_DAY": 0.50,
    "MAX_BOOKS_PER_MEMBER": 5,
    "DEFAULT_TOTAL_COPIES": 1,
    "MAX_TOTAL_COPIES": 100
  }
}
```

## API Endpoints

### Books
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/books` | List all books |
| POST | `/api/books` | Create a book |
| PUT | `/api/books/:id` | Update a book |
| DELETE | `/api/books/:id` | Delete a book |
| GET | `/api/books/:id/can-delete` | Check if deletable |

### Members
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/members` | List all members |
| POST | `/api/members` | Create a member |
| PUT | `/api/members/:id` | Update a member |
| DELETE | `/api/members/:id` | Delete a member |
| GET | `/api/members/:id/can-delete` | Check if deletable |

### Borrowing
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/borrow` | Borrow a book |
| POST | `/api/return` | Return a book |
| GET | `/api/borrowed` | List borrowed books |
| GET | `/api/overdue` | List overdue books |
| GET | `/api/config` | Get library settings |

## Features

- **Book Management**: Add, edit, delete books with copy tracking
- **Member Management**: Register members with email validation
- **Borrowing System**: Borrow/return with automatic due date calculation
- **Overdue Tracking**: Automatic fine calculation based on config
- **Validation**: 
  - Max books per member limit
  - Cannot delete borrowed books/members with active loans
  - Email format and duplicate validation
  - Total copies limits (min/max)
- **Error Handling**: Custom exceptions with user-friendly messages

## Testing

Run the test script to verify all API endpoints:
```bash
python test_api.py
```

## Design Patterns Used

- **Layered Architecture**: Controllers → BL → DAO
- **Singleton**: Database configuration reader
- **Unit of Work**: Transaction management
- **Repository**: DAO pattern for data access
