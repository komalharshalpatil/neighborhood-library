from flask import Blueprint, jsonify, request
from bl import BookBL
from bl.book_bl import BookError
from database import DatabaseConnectionError
from config import Config
from logging_config import get_logger

logger = get_logger(__name__)

book_bp = Blueprint('books', __name__, url_prefix='/api/books')

# Use factory function for dependency injection support
def get_book_bl():
    return BookBL()


@book_bp.route('', methods=['GET'])
def get_books():
    """Get all books with optional search and pagination.
    
    Query params:
        search: Filter by title, author, or ISBN
        limit: Max results (default from config, max from config)
        offset: Skip N results (default 0)
    """
    try:
        search = request.args.get('search', '')
        limit = min(int(request.args.get('limit', Config.DEFAULT_PAGE_SIZE)), Config.MAX_PAGE_SIZE)
        offset = max(int(request.args.get('offset', 0)), 0)
        
        book_bl = get_book_bl()
        result = book_bl.get_all_books(search if search else None, limit, offset)
        logger.info("GET /api/books", search=search, limit=limit, offset=offset)
        return jsonify(result)
    except ValueError as e:
        return jsonify({'error': str(e)}), 400
    except DatabaseConnectionError:
        logger.error("Database connection error on GET /api/books")
        return jsonify({'error': 'Database connection error. Please try again later.'}), 503
    except Exception as e:
        logger.exception("Unexpected error on GET /api/books")
        return jsonify({'error': 'An unexpected error occurred'}), 500


@book_bp.route('/<int:book_id>', methods=['GET'])
def get_book(book_id):
    """Get a single book by ID."""
    try:
        book_bl = get_book_bl()
        book = book_bl.get_book_by_id(book_id)
        if not book:
            return jsonify({'error': 'Book not found'}), 404
        logger.info("GET /api/books/{id}", book_id=book_id)
        return jsonify(book)
    except ValueError as e:
        return jsonify({'error': str(e)}), 400
    except DatabaseConnectionError:
        logger.error("Database connection error on GET /api/books/{id}", book_id=book_id)
        return jsonify({'error': 'Database connection error. Please try again later.'}), 503
    except Exception as e:
        logger.exception("Unexpected error on GET /api/books/{id}", book_id=book_id)
        return jsonify({'error': 'An unexpected error occurred'}), 500


@book_bp.route('', methods=['POST'])
def create_book():
    """Create a new book."""
    try:
        data = request.json
        if not data:
            return jsonify({'error': 'Request body is required'}), 400
        book_bl = get_book_bl()
        book = book_bl.create_book(data)
        logger.info("POST /api/books", book_id=book['id'])
        return jsonify(book), 201
    except ValueError as e:
        return jsonify({'error': str(e)}), 400
    except BookError as e:
        return jsonify({'error': str(e)}), 400
    except DatabaseConnectionError:
        logger.error("Database connection error on POST /api/books")
        return jsonify({'error': 'Database connection error. Please try again later.'}), 503
    except Exception as e:
        logger.exception("Unexpected error on POST /api/books")
        return jsonify({'error': 'An unexpected error occurred'}), 500


@book_bp.route('/<int:book_id>', methods=['PUT'])
def update_book(book_id):
    """Update a book."""
    try:
        data = request.json
        if not data:
            return jsonify({'error': 'Request body is required'}), 400
        book_bl = get_book_bl()
        book = book_bl.update_book(book_id, data)
        logger.info("PUT /api/books/{id}", book_id=book_id)
        return jsonify(book)
    except ValueError as e:
        return jsonify({'error': str(e)}), 400
    except BookError as e:
        return jsonify({'error': str(e)}), 400
    except DatabaseConnectionError:
        logger.error("Database connection error on PUT /api/books/{id}", book_id=book_id)
        return jsonify({'error': 'Database connection error. Please try again later.'}), 503
    except Exception as e:
        logger.exception("Unexpected error on PUT /api/books/{id}", book_id=book_id)
        return jsonify({'error': 'An unexpected error occurred'}), 500


@book_bp.route('/<int:book_id>', methods=['DELETE'])
def delete_book(book_id):
    """Delete a book."""
    try:
        book_bl = get_book_bl()
        book_bl.delete_book(book_id)
        logger.info("DELETE /api/books/{id}", book_id=book_id)
        return jsonify({'message': 'Book deleted'})
    except ValueError as e:
        return jsonify({'error': str(e)}), 400
    except BookError as e:
        return jsonify({'error': str(e)}), 400
    except DatabaseConnectionError:
        logger.error("Database connection error on DELETE /api/books/{id}", book_id=book_id)
        return jsonify({'error': 'Database connection error. Please try again later.'}), 503
    except Exception as e:
        logger.exception("Unexpected error on DELETE /api/books/{id}", book_id=book_id)
        return jsonify({'error': 'An unexpected error occurred'}), 500


@book_bp.route('/<int:book_id>/can-delete', methods=['GET'])
def can_delete_book(book_id):
    """Check if a book can be deleted."""
    try:
        book_bl = get_book_bl()
        result = book_bl.can_delete_book(book_id)
        return jsonify(result)
    except ValueError as e:
        return jsonify({'error': str(e)}), 404
    except DatabaseConnectionError:
        logger.error("Database connection error on GET /api/books/{id}/can-delete", book_id=book_id)
        return jsonify({'error': 'Database connection error. Please try again later.'}), 503
    except Exception as e:
        logger.exception("Unexpected error on GET /api/books/{id}/can-delete", book_id=book_id)
        return jsonify({'error': 'An unexpected error occurred'}), 500
