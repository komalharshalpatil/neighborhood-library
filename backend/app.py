"""
Main entry point for the Library Management System.
Initializes Flask app and registers all controllers.
No business logic here - only app configuration and route registration.
"""
import os
from pathlib import Path
from flask import Flask, jsonify
from flask_cors import CORS

# Load .env file from parent directory (neighborhood-library/.env)
from dotenv import load_dotenv
env_path = Path(__file__).parent.parent / '.env'
load_dotenv(env_path)

from controllers import book_bp, member_bp, borrowing_bp
from config import Config
from logging_config import setup_logging, get_logger
from database import init_pool_from_env, get_pool

# Initialize structured logging
setup_logging(
    level=os.environ.get('LOG_LEVEL', 'INFO'),
    json_format=os.environ.get('LOG_FORMAT', 'json').lower() == 'json'
)

logger = get_logger(__name__)


def create_app():
    """Application factory pattern."""
    app = Flask(__name__)
    CORS(app)

    # Initialize database connection pool from environment variables
    try:
        init_pool_from_env()
        logger.info("Database connection pool initialized")
    except Exception as e:
        logger.error("Failed to initialize database pool", error=str(e))
        # Don't fail startup - pool will be initialized on first request if env vars are set

    # Register blueprints (controllers)
    app.register_blueprint(book_bp)
    app.register_blueprint(member_bp)
    app.register_blueprint(borrowing_bp)

    # Health check endpoint
    @app.route('/api/health', methods=['GET'])
    def health_check():
        pool = get_pool()
        return jsonify({
            'status': 'healthy',
            'database_pool': 'initialized' if pool.is_initialized else 'not_initialized'
        })

    # Config endpoint for frontend
    @app.route('/api/config', methods=['GET'])
    def get_config():
        return jsonify({
            'LOAN_PERIOD_DAYS': Config.LOAN_PERIOD_DAYS,
            'FINE_PER_DAY': Config.FINE_PER_DAY,
            'MAX_BOOKS_PER_MEMBER': Config.MAX_BOOKS_PER_MEMBER,
            'DEFAULT_TOTAL_COPIES': Config.DEFAULT_TOTAL_COPIES,
            'MAX_TOTAL_COPIES': Config.MAX_TOTAL_COPIES
        })

    # Global error handler
    @app.errorhandler(Exception)
    def handle_error(e):
        logger.exception("Unhandled exception", error=str(e))
        return jsonify({'error': 'An internal error occurred'}), 500

    logger.info("Application initialized")
    return app


# Create app instance
app = create_app()

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
