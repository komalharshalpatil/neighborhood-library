from flask import Blueprint, jsonify, request
from bl import MemberBL
from bl.member_bl import MemberError
from database import DatabaseConnectionError

member_bp = Blueprint('members', __name__, url_prefix='/api/members')
member_bl = MemberBL()


@member_bp.route('', methods=['GET'])
def get_members():
    """Get all members with optional search."""
    try:
        search = request.args.get('search', '')
        members = member_bl.get_all_members(search if search else None)
        return jsonify(members)
    except DatabaseConnectionError:
        return jsonify({'error': 'Database connection error. Please try again later.'}), 503
    except Exception:
        return jsonify({'error': 'An unexpected error occurred'}), 500


@member_bp.route('', methods=['POST'])
def create_member():
    """Create a new member."""
    try:
        data = request.json
        if not data:
            return jsonify({'error': 'Request body is required'}), 400
        member = member_bl.create_member(data)
        return jsonify(member), 201
    except ValueError as e:
        return jsonify({'error': str(e)}), 400
    except MemberError as e:
        return jsonify({'error': str(e)}), 400
    except DatabaseConnectionError:
        return jsonify({'error': 'Database connection error. Please try again later.'}), 503
    except Exception:
        return jsonify({'error': 'An unexpected error occurred'}), 500


@member_bp.route('/<int:member_id>', methods=['PUT'])
def update_member(member_id):
    """Update a member."""
    try:
        data = request.json
        if not data:
            return jsonify({'error': 'Request body is required'}), 400
        member = member_bl.update_member(member_id, data)
        return jsonify(member)
    except ValueError as e:
        return jsonify({'error': str(e)}), 400
    except MemberError as e:
        return jsonify({'error': str(e)}), 400
    except DatabaseConnectionError:
        return jsonify({'error': 'Database connection error. Please try again later.'}), 503
    except Exception:
        return jsonify({'error': 'An unexpected error occurred'}), 500


@member_bp.route('/<int:member_id>', methods=['DELETE'])
def delete_member(member_id):
    """Delete a member."""
    try:
        member_bl.delete_member(member_id)
        return jsonify({'message': 'Member deleted'})
    except ValueError as e:
        return jsonify({'error': str(e)}), 400
    except MemberError as e:
        return jsonify({'error': str(e)}), 400
    except DatabaseConnectionError:
        return jsonify({'error': 'Database connection error. Please try again later.'}), 503
    except Exception:
        return jsonify({'error': 'An unexpected error occurred'}), 500


@member_bp.route('/<int:member_id>/can-delete', methods=['GET'])
def can_delete_member(member_id):
    """Check if a member can be deleted."""
    try:
        result = member_bl.can_delete_member(member_id)
        return jsonify(result)
    except ValueError as e:
        return jsonify({'error': str(e)}), 404
    except DatabaseConnectionError:
        return jsonify({'error': 'Database connection error. Please try again later.'}), 503
    except Exception:
        return jsonify({'error': 'An unexpected error occurred'}), 500
