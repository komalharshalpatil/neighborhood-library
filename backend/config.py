import os
import json

# Load JSON config
CONFIG_PATH = os.path.join(os.path.dirname(__file__), 'app_config.json')


def load_json_config():
    """Load configuration from JSON file."""
    try:
        with open(CONFIG_PATH, 'r') as f:
            return json.load(f)
    except FileNotFoundError:
        print(f"Warning: {CONFIG_PATH} not found, using defaults")
        return {}


_json_config = load_json_config()


class Config:
    """
    Application configuration.
    Reads from app_config.json file.
    """
    # Library settings (from JSON config)
    LOAN_PERIOD_DAYS = _json_config.get('library_settings', {}).get('LOAN_PERIOD_DAYS', 14)
    FINE_PER_DAY = _json_config.get('library_settings', {}).get('FINE_PER_DAY', 0.50)
    MAX_BOOKS_PER_MEMBER = _json_config.get('library_settings', {}).get('MAX_BOOKS_PER_MEMBER', 5)
    DEFAULT_TOTAL_COPIES = _json_config.get('library_settings', {}).get('DEFAULT_TOTAL_COPIES', 1)
    MAX_TOTAL_COPIES = _json_config.get('library_settings', {}).get('MAX_TOTAL_COPIES', 100)
    
    # Pagination settings (from JSON config)
    DEFAULT_PAGE_SIZE = _json_config.get('pagination_settings', {}).get('DEFAULT_PAGE_SIZE', 100)
    MAX_PAGE_SIZE = _json_config.get('pagination_settings', {}).get('MAX_PAGE_SIZE', 1000)
