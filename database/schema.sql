-- Neighborhood Library Database Schema
-- PostgreSQL

-- Drop tables if they exist (for clean setup)
DROP TABLE IF EXISTS borrowings CASCADE;
DROP TABLE IF EXISTS books CASCADE;
DROP TABLE IF EXISTS members CASCADE;

-- Members table
CREATE TABLE members (
    id SERIAL PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(100) UNIQUE NOT NULL,
    phone VARCHAR(20),
    address TEXT,
    membership_date DATE DEFAULT CURRENT_DATE,
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Books table
CREATE TABLE books (
    id SERIAL PRIMARY KEY,
    title VARCHAR(255) NOT NULL,
    author VARCHAR(100) NOT NULL,
    isbn VARCHAR(20) UNIQUE,
    publisher VARCHAR(100),
    publication_year INTEGER,
    genre VARCHAR(50),
    total_copies INTEGER DEFAULT 1 CHECK (total_copies >= 0),
    available_copies INTEGER DEFAULT 1 CHECK (available_copies >= 0),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CHECK (available_copies <= total_copies)
);

-- Borrowings table
CREATE TABLE borrowings (
    id SERIAL PRIMARY KEY,
    book_id INTEGER NOT NULL REFERENCES books(id) ON DELETE CASCADE,
    member_id INTEGER NOT NULL REFERENCES members(id) ON DELETE CASCADE,
    borrow_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    due_date TIMESTAMP NOT NULL,
    return_date TIMESTAMP,
    status VARCHAR(20) DEFAULT 'borrowed' CHECK (status IN ('borrowed', 'returned')),
    fine_amount DECIMAL(10, 2) DEFAULT 0.00,
    notes TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Indexes for query performance
CREATE INDEX idx_borrowings_member ON borrowings(member_id);
CREATE INDEX idx_borrowings_book ON borrowings(book_id);
CREATE INDEX idx_borrowings_status ON borrowings(status);
CREATE INDEX idx_books_title ON books(title);
CREATE INDEX idx_members_email ON members(email);

-- Auto-update updated_at timestamp
CREATE OR REPLACE FUNCTION update_timestamp()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = CURRENT_TIMESTAMP;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER members_timestamp BEFORE UPDATE ON members
    FOR EACH ROW EXECUTE FUNCTION update_timestamp();

CREATE TRIGGER books_timestamp BEFORE UPDATE ON books
    FOR EACH ROW EXECUTE FUNCTION update_timestamp();

CREATE TRIGGER borrowings_timestamp BEFORE UPDATE ON borrowings
    FOR EACH ROW EXECUTE FUNCTION update_timestamp();

-- Sample data
INSERT INTO members (name, email, phone, address) VALUES
    ('John Doe', 'john.doe@email.com', '555-0101', '123 Main St'),
    ('Jane Smith', 'jane.smith@email.com', '555-0102', '456 Oak Ave'),
    ('Bob Wilson', 'bob.wilson@email.com', '555-0103', '789 Pine Rd');

INSERT INTO books (title, author, isbn, genre, total_copies, available_copies) VALUES
    ('The Great Gatsby', 'F. Scott Fitzgerald', '978-0743273565', 'Fiction', 3, 3),
    ('To Kill a Mockingbird', 'Harper Lee', '978-0061120084', 'Fiction', 2, 2),
    ('1984', 'George Orwell', '978-0451524935', 'Dystopian', 2, 2),
    ('Pride and Prejudice', 'Jane Austen', '978-0141439518', 'Romance', 1, 1),
    ('The Catcher in the Rye', 'J.D. Salinger', '978-0316769488', 'Fiction', 2, 2);
