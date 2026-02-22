"""
Main entry point for the Library Management System.
Initializes Flask app and registers all controllers.
No business logic here - only app configuration and route registration.
"""
from flask import Flask, jsonify
from flask_cors import CORS

from controllers import book_bp, member_bp, borrowing_bp
from config import Config


def create_app():
    """Application factory pattern."""
    app = Flask(__name__)
    CORS(app)

    # Register blueprints (controllers)
    app.register_blueprint(book_bp)
    app.register_blueprint(member_bp)
    app.register_blueprint(borrowing_bp)

    # Health check endpoint
    @app.route('/api/health', methods=['GET'])
    def health_check():
        return jsonify({'status': 'healthy'})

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
        return jsonify({'error': str(e)}), 500

    return app


# Create app instance
app = create_app()

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
