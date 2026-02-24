# Neighborhood Library Service

A full-stack application for managing a small neighborhood library's members, books, and lending operations.

## Tech Stack

- **Backend**: Python (Flask) with REST API - Clean Layered Architecture
- **Frontend**: React.js (Next.js) with TypeScript
- **Database**: PostgreSQL with Connection Pooling

## Architecture

```
Backend Architecture (Clean Layered):
├── Controllers    → HTTP requests/responses, pagination params
├── Business Logic → Validations, business rules (DI-enabled)
├── DAO Layer      → Database CRUD with explicit columns
├── Interfaces     → Abstract base classes for DI/testing
└── Database       → Connection pooling, Unit of Work pattern

Frontend Architecture (Component-Based):
├── Pages          → Next.js app router pages
├── Components     → Modular UI (books/, members/, borrowing/, ui/)
├── Hooks          → Custom hooks per entity (useBooks, useMembers, etc.)
└── Lib            → API client, constants, schemas, utilities
```

## Project Structure

```
neighborhood-library/
├── backend/
│   ├── app.py              # Flask app entry point (loads .env)
│   ├── app_config.json     # Library settings (no credentials)
│   ├── config.py           # Config loader
│   ├── logging_config.py   # Structured JSON logging
│   ├── controllers/        # HTTP route handlers
│   ├── bl/                 # Business logic layer (DI-enabled)
│   ├── dao/                # Data access objects
│   ├── database/           # Connection pool & Unit of Work
│   └── interfaces/         # Abstract interfaces for DAO/BL
├── frontend/
│   └── src/
│       ├── app/            # Next.js pages & styles
│       ├── components/     # Modular React components
│       │   ├── books/      # BooksTab, BookForm
│       │   ├── members/    # MembersTab, MemberForm
│       │   ├── borrowing/  # BorrowingTab
│       │   ├── dashboard/  # Dashboard
│       │   └── ui/         # Reusable: DataTable, Modal, etc.
│       ├── hooks/          # useBooks, useMembers, useBorrowing, useLibraryData
│       └── lib/            # api.ts, constants.ts, schemas.ts, utils.ts
├── database/
│   └── schema.sql          # Database schema
├── .env.example            # Environment variables template
├── test_api.py             # API test script
└── docker-compose.yml
```

## Quick Start

### Using Docker
```bash
cp .env.example .env
# Edit .env with your database password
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
venv\Scripts\activate  # Windows
pip install -r requirements.txt
python app.py  # Auto-loads .env from parent directory
```

3. **Frontend**:
```bash
cd frontend
npm install
npm run dev
```

## Configuration

### Environment Variables (.env)

```bash
DB_HOST=localhost
DB_USER=postgres
DB_PASSWORD=your_secure_password
DB_NAME=library_db
DB_POOL_MIN=2
DB_POOL_MAX=10
LOG_LEVEL=INFO
LOG_FORMAT=json
```

### Library Settings (app_config.json)

```json
{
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
| GET | `/api/books?limit=&offset=&search=` | List books (paginated) |
| GET | `/api/books/:id` | Get single book |
| POST | `/api/books` | Create a book |
| PUT | `/api/books/:id` | Update a book |
| DELETE | `/api/books/:id` | Delete a book |
| GET | `/api/books/:id/can-delete` | Check if deletable |

### Members
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/members?limit=&offset=&search=` | List members (paginated) |
| GET | `/api/members/:id` | Get single member |
| POST | `/api/members` | Create a member |
| PUT | `/api/members/:id` | Update a member |
| DELETE | `/api/members/:id` | Delete a member |
| GET | `/api/members/:id/can-delete` | Check if deletable |

### Borrowing
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/borrow` | Borrow a book |
| POST | `/api/return` | Return a book |
| GET | `/api/borrowed?limit=&offset=` | List borrowed (paginated) |
| GET | `/api/borrowed/:id` | Get single borrowing |
| GET | `/api/overdue?limit=&offset=` | List overdue (paginated) |

### System
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/health` | Health check with pool status |
| GET | `/api/config` | Get library settings |

### Pagination Response Format
```json
{
  "data": [...],
  "pagination": { "total": 100, "limit": 10, "offset": 0, "has_more": true }
}
```

## Features

### Backend
- Server-side pagination with limit/offset/search
- Structured JSON logging for monitoring
- Connection pooling (ThreadedConnectionPool)
- Dependency injection for testable BL layer
- Interface abstractions (ABC) for DAO/BL
- SQL injection prevention (parameterized queries, identifier quoting)
- Accurate fine calculation using EXTRACT(EPOCH)
- Environment-based configuration (no hardcoded credentials)

### Frontend
- Modular component architecture (by entity)
- Reusable DataTable with sorting, pagination, empty states
- Reusable Modal and ModalFooter components
- Custom hooks per entity (useBooks, useMembers, etc.)
- Centralized API endpoints in constants.ts
- CSS Modules (no inline styles)
- Action buttons disabled during API operations
- Loading states and skeleton loaders
- Error boundary for graceful error handling
- Dashboard auto-refresh when returning books

## Design Patterns

- **Layered Architecture**: Controllers → BL → DAO
- **Dependency Injection**: BL classes accept DAO factories
- **Interface Segregation**: Abstract base classes for DAO/BL
- **Unit of Work**: Transaction management with connection pooling
- **Repository Pattern**: DAO for data access
- **Singleton**: Connection pool instance
- **Component Composition**: Reusable UI components
- **Custom Hooks**: Encapsulated state logic per entity

## Testing

```bash
python test_api.py
```