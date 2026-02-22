from flask import Blueprint, jsonify, request
from bl import BookBL
from bl.book_bl import BookError
from database import DatabaseConnectionError

book_bp = Blueprint('books', __name__, url_prefix='/api/books')
book_bl = BookBL()


@book_bp.route('', methods=['GET'])
def get_books():
    """Get all books with optional search."""
    try:
        search = request.args.get('search', '')
        books = book_bl.get_all_books(search if search else None)
        return jsonify(books)
    except DatabaseConnectionError:
        return jsonify({'error': 'Database connection error. Please try again later.'}), 503
    except Exception:
        return jsonify({'error': 'An unexpected error occurred'}), 500


@book_bp.route('', methods=['POST'])
def create_book():
    """Create a new book."""
    try:
        data = request.json
        if not data:
            return jsonify({'error': 'Request body is required'}), 400
        book = book_bl.create_book(data)
        return jsonify(book), 201
    except ValueError as e:
        return jsonify({'error': str(e)}), 400
    except BookError as e:
        return jsonify({'error': str(e)}), 400
    except DatabaseConnectionError:
        return jsonify({'error': 'Database connection error. Please try again later.'}), 503
    except Exception:
        return jsonify({'error': 'An unexpected error occurred'}), 500


@book_bp.route('/<int:book_id>', methods=['PUT'])
def update_book(book_id):
    """Update a book."""
    try:
        data = request.json
        if not data:
            return jsonify({'error': 'Request body is required'}), 400
        book = book_bl.update_book(book_id, data)
        return jsonify(book)
    except ValueError as e:
        return jsonify({'error': str(e)}), 400
    except BookError as e:
        return jsonify({'error': str(e)}), 400
    except DatabaseConnectionError:
        return jsonify({'error': 'Database connection error. Please try again later.'}), 503
    except Exception:
        return jsonify({'error': 'An unexpected error occurred'}), 500


@book_bp.route('/<int:book_id>', methods=['DELETE'])
def delete_book(book_id):
    """Delete a book."""
    try:
        book_bl.delete_book(book_id)
        return jsonify({'message': 'Book deleted'})
    except ValueError as e:
        return jsonify({'error': str(e)}), 400
    except BookError as e:
        return jsonify({'error': str(e)}), 400
    except DatabaseConnectionError:
        return jsonify({'error': 'Database connection error. Please try again later.'}), 503
    except Exception:
        return jsonify({'error': 'An unexpected error occurred'}), 500


@book_bp.route('/<int:book_id>/can-delete', methods=['GET'])
def can_delete_book(book_id):
    """Check if a book can be deleted."""
    try:
        result = book_bl.can_delete_book(book_id)
        return jsonify(result)
    except ValueError as e:
        return jsonify({'error': str(e)}), 404
    except DatabaseConnectionError:
        return jsonify({'error': 'Database connection error. Please try again later.'}), 503
    except Exception:
        return jsonify({'error': 'An unexpected error occurred'}), 500
