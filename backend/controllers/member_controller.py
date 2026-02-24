from flask import Blueprint, jsonify, request
from bl import MemberBL
from bl.member_bl import MemberError
from database import DatabaseConnectionError
from config import Config
from logging_config import get_logger

logger = get_logger(__name__)

member_bp = Blueprint('members', __name__, url_prefix='/api/members')

# Use factory function for dependency injection support
def get_member_bl():
    return MemberBL()


@member_bp.route('', methods=['GET'])
def get_members():
    """Get all members with optional search and pagination.
    
    Query params:
        search: Filter by name or email
        limit: Max results (default from config, max from config)
        offset: Skip N results (default 0)
    """
    try:
        search = request.args.get('search', '')
        limit = min(int(request.args.get('limit', Config.DEFAULT_PAGE_SIZE)), Config.MAX_PAGE_SIZE)
        offset = max(int(request.args.get('offset', 0)), 0)
        
        member_bl = get_member_bl()
        result = member_bl.get_all_members(search if search else None, limit, offset)
        logger.info("GET /api/members", search=search, limit=limit, offset=offset)
        return jsonify(result)
    except ValueError as e:
        return jsonify({'error': str(e)}), 400
    except DatabaseConnectionError:
        logger.error("Database connection error on GET /api/members")
        return jsonify({'error': 'Database connection error. Please try again later.'}), 503
    except Exception as e:
        logger.exception("Unexpected error on GET /api/members")
        return jsonify({'error': 'An unexpected error occurred'}), 500


@member_bp.route('/<int:member_id>', methods=['GET'])
def get_member(member_id):
    """Get a single member by ID."""
    try:
        member_bl = get_member_bl()
        member = member_bl.get_member_by_id(member_id)
        if not member:
            return jsonify({'error': 'Member not found'}), 404
        logger.info("GET /api/members/{id}", member_id=member_id)
        return jsonify(member)
    except ValueError as e:
        return jsonify({'error': str(e)}), 400
    except DatabaseConnectionError:
        logger.error("Database connection error on GET /api/members/{id}", member_id=member_id)
        return jsonify({'error': 'Database connection error. Please try again later.'}), 503
    except Exception as e:
        logger.exception("Unexpected error on GET /api/members/{id}", member_id=member_id)
        return jsonify({'error': 'An unexpected error occurred'}), 500


@member_bp.route('', methods=['POST'])
def create_member():
    """Create a new member."""
    try:
        data = request.json
        if not data:
            return jsonify({'error': 'Request body is required'}), 400
        member_bl = get_member_bl()
        member = member_bl.create_member(data)
        logger.info("POST /api/members", member_id=member['id'])
        return jsonify(member), 201
    except ValueError as e:
        return jsonify({'error': str(e)}), 400
    except MemberError as e:
        return jsonify({'error': str(e)}), 400
    except DatabaseConnectionError:
        logger.error("Database connection error on POST /api/members")
        return jsonify({'error': 'Database connection error. Please try again later.'}), 503
    except Exception as e:
        logger.exception("Unexpected error on POST /api/members")
        return jsonify({'error': 'An unexpected error occurred'}), 500


@member_bp.route('/<int:member_id>', methods=['PUT'])
def update_member(member_id):
    """Update a member."""
    try:
        data = request.json
        if not data:
            return jsonify({'error': 'Request body is required'}), 400
        member_bl = get_member_bl()
        member = member_bl.update_member(member_id, data)
        logger.info("PUT /api/members/{id}", member_id=member_id)
        return jsonify(member)
    except ValueError as e:
        return jsonify({'error': str(e)}), 400
    except MemberError as e:
        return jsonify({'error': str(e)}), 400
    except DatabaseConnectionError:
        logger.error("Database connection error on PUT /api/members/{id}", member_id=member_id)
        return jsonify({'error': 'Database connection error. Please try again later.'}), 503
    except Exception as e:
        logger.exception("Unexpected error on PUT /api/members/{id}", member_id=member_id)
        return jsonify({'error': 'An unexpected error occurred'}), 500


@member_bp.route('/<int:member_id>', methods=['DELETE'])
def delete_member(member_id):
    """Delete a member."""
    try:
        member_bl = get_member_bl()
        member_bl.delete_member(member_id)
        logger.info("DELETE /api/members/{id}", member_id=member_id)
        return jsonify({'message': 'Member deleted'})
    except ValueError as e:
        return jsonify({'error': str(e)}), 400
    except MemberError as e:
        return jsonify({'error': str(e)}), 400
    except DatabaseConnectionError:
        logger.error("Database connection error on DELETE /api/members/{id}", member_id=member_id)
        return jsonify({'error': 'Database connection error. Please try again later.'}), 503
    except Exception as e:
        logger.exception("Unexpected error on DELETE /api/members/{id}", member_id=member_id)
        return jsonify({'error': 'An unexpected error occurred'}), 500


@member_bp.route('/<int:member_id>/can-delete', methods=['GET'])
def can_delete_member(member_id):
    """Check if a member can be deleted."""
    try:
        member_bl = get_member_bl()
        result = member_bl.can_delete_member(member_id)
        return jsonify(result)
    except ValueError as e:
        return jsonify({'error': str(e)}), 404
    except DatabaseConnectionError:
        logger.error("Database connection error on GET /api/members/{id}/can-delete", member_id=member_id)
        return jsonify({'error': 'Database connection error. Please try again later.'}), 503
    except Exception as e:
        logger.exception("Unexpected error on GET /api/members/{id}/can-delete", member_id=member_id)
        return jsonify({'error': 'An unexpected error occurred'}), 500
