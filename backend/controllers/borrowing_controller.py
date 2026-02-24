from flask import Blueprint, jsonify, request
from bl import BorrowingBL
from bl.borrowing_bl import BorrowingError
from database import DatabaseConnectionError
from config import Config
from logging_config import get_logger

logger = get_logger(__name__)

borrowing_bp = Blueprint('borrowing', __name__, url_prefix='/api')

# Use factory function for dependency injection support
def get_borrowing_bl():
    return BorrowingBL()


@borrowing_bp.route('/borrow', methods=['POST'])
def borrow_book():
    """Record a book borrowing."""
    try:
        data = request.json
        if not data:
            return jsonify({'success': False, 'message': 'Request body is required'}), 200
        borrowing_bl = get_borrowing_bl()
        borrowing = borrowing_bl.borrow_book(data)
        logger.info("POST /api/borrow", borrowing_id=borrowing['id'])
        return jsonify({'success': True, 'data': borrowing}), 201
    except ValueError as e:
        return jsonify({'success': False, 'message': str(e)}), 200
    except BorrowingError as e:
        return jsonify({'success': False, 'message': str(e)}), 200
    except DatabaseConnectionError:
        logger.error("Database connection error on POST /api/borrow")
        return jsonify({'success': False, 'message': 'Database connection error. Please try again later.'}), 503
    except Exception as e:
        logger.exception("Unexpected error on POST /api/borrow")
        return jsonify({'success': False, 'message': 'An unexpected error occurred'}), 500


@borrowing_bp.route('/return', methods=['POST'])
def return_book():
    """Record a book return."""
    try:
        data = request.json
        if not data:
            return jsonify({'error': 'Request body is required'}), 400
        borrowing_bl = get_borrowing_bl()
        result = borrowing_bl.return_book(data)
        logger.info("POST /api/return")
        return jsonify(result)
    except ValueError as e:
        return jsonify({'error': str(e)}), 400
    except BorrowingError as e:
        return jsonify({'error': str(e)}), 400
    except DatabaseConnectionError:
        logger.error("Database connection error on POST /api/return")
        return jsonify({'error': 'Database connection error. Please try again later.'}), 503
    except Exception as e:
        logger.exception("Unexpected error on POST /api/return")
        return jsonify({'error': 'An unexpected error occurred'}), 500


@borrowing_bp.route('/borrowed', methods=['GET'])
def get_borrowed_books():
    """Get all currently borrowed books with pagination.
    
    Query params:
        limit: Max results (default from config, max from config)
        offset: Skip N results (default 0)
    """
    try:
        limit = min(int(request.args.get('limit', Config.DEFAULT_PAGE_SIZE)), Config.MAX_PAGE_SIZE)
        offset = max(int(request.args.get('offset', 0)), 0)
        
        borrowing_bl = get_borrowing_bl()
        result = borrowing_bl.get_borrowed_books(limit, offset)
        logger.info("GET /api/borrowed", limit=limit, offset=offset)
        return jsonify(result)
    except ValueError as e:
        return jsonify({'error': str(e)}), 400
    except DatabaseConnectionError:
        logger.error("Database connection error on GET /api/borrowed")
        return jsonify({'error': 'Database connection error. Please try again later.'}), 503
    except Exception as e:
        logger.exception("Unexpected error on GET /api/borrowed")
        return jsonify({'error': 'An unexpected error occurred'}), 500


@borrowing_bp.route('/borrowed/<int:borrowing_id>', methods=['GET'])
def get_borrowing(borrowing_id):
    """Get a single borrowing record by ID."""
    try:
        borrowing_bl = get_borrowing_bl()
        borrowing = borrowing_bl.get_borrowing_by_id(borrowing_id)
        if not borrowing:
            return jsonify({'error': 'Borrowing record not found'}), 404
        logger.info("GET /api/borrowed/{id}", borrowing_id=borrowing_id)
        return jsonify(borrowing)
    except ValueError as e:
        return jsonify({'error': str(e)}), 400
    except DatabaseConnectionError:
        logger.error("Database connection error on GET /api/borrowed/{id}", borrowing_id=borrowing_id)
        return jsonify({'error': 'Database connection error. Please try again later.'}), 503
    except Exception as e:
        logger.exception("Unexpected error on GET /api/borrowed/{id}", borrowing_id=borrowing_id)
        return jsonify({'error': 'An unexpected error occurred'}), 500


@borrowing_bp.route('/overdue', methods=['GET'])
def get_overdue_books():
    """Get all overdue books with pagination.
    
    Query params:
        limit: Max results (default from config, max from config)
        offset: Skip N results (default 0)
    """
    try:
        limit = min(int(request.args.get('limit', Config.DEFAULT_PAGE_SIZE)), Config.MAX_PAGE_SIZE)
        offset = max(int(request.args.get('offset', 0)), 0)
        
        borrowing_bl = get_borrowing_bl()
        result = borrowing_bl.get_overdue_books(limit, offset)
        logger.info("GET /api/overdue", limit=limit, offset=offset)
        return jsonify(result)
    except ValueError as e:
        return jsonify({'error': str(e)}), 400
    except DatabaseConnectionError:
        logger.error("Database connection error on GET /api/overdue")
        return jsonify({'error': 'Database connection error. Please try again later.'}), 503
    except Exception as e:
        logger.exception("Unexpected error on GET /api/overdue")
        return jsonify({'error': 'An unexpected error occurred'}), 500
