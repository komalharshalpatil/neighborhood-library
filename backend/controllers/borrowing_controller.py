from flask import Blueprint, jsonify, request
from bl import BorrowingBL
from bl.borrowing_bl import BorrowingError
from database import DatabaseConnectionError

borrowing_bp = Blueprint('borrowing', __name__, url_prefix='/api')
borrowing_bl = BorrowingBL()


@borrowing_bp.route('/borrow', methods=['POST'])
def borrow_book():
    """Record a book borrowing."""
    try:
        data = request.json
        if not data:
            return jsonify({'success': False, 'message': 'Request body is required'}), 200
        borrowing = borrowing_bl.borrow_book(data)
        return jsonify({'success': True, 'data': borrowing}), 201
    except ValueError as e:
        return jsonify({'success': False, 'message': str(e)}), 200
    except BorrowingError as e:
        return jsonify({'success': False, 'message': str(e)}), 200
    except DatabaseConnectionError as e:
        return jsonify({'success': False, 'message': 'Database connection error. Please try again later.'}), 503
    except Exception as e:
        return jsonify({'success': False, 'message': 'An unexpected error occurred'}), 500


@borrowing_bp.route('/return', methods=['POST'])
def return_book():
    """Record a book return."""
    try:
        data = request.json
        if not data:
            return jsonify({'error': 'Request body is required'}), 400
        result = borrowing_bl.return_book(data)
        return jsonify(result)
    except ValueError as e:
        return jsonify({'error': str(e)}), 400
    except BorrowingError as e:
        return jsonify({'error': str(e)}), 400
    except DatabaseConnectionError:
        return jsonify({'error': 'Database connection error. Please try again later.'}), 503
    except Exception:
        return jsonify({'error': 'An unexpected error occurred'}), 500


@borrowing_bp.route('/borrowed', methods=['GET'])
def get_borrowed_books():
    """Get all currently borrowed books."""
    try:
        borrowed = borrowing_bl.get_borrowed_books()
        return jsonify(borrowed)
    except DatabaseConnectionError:
        return jsonify({'error': 'Database connection error. Please try again later.'}), 503
    except Exception:
        return jsonify({'error': 'An unexpected error occurred'}), 500


@borrowing_bp.route('/overdue', methods=['GET'])
def get_overdue_books():
    """Get all overdue books."""
    try:
        overdue = borrowing_bl.get_overdue_books()
        return jsonify(overdue)
    except DatabaseConnectionError:
        return jsonify({'error': 'Database connection error. Please try again later.'}), 503
    except Exception:
        return jsonify({'error': 'An unexpected error occurred'}), 500
