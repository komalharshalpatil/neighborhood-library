import os
import json


class ConfigurationError(Exception):
    """Custom exception for configuration errors."""
    pass


class ConfigurationReader:
    """Reads configuration from JSON file."""
    
    _instance = None

    def __new__(cls, config_path=None):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._config = None
            cls._instance._load_config(config_path)
        return cls._instance

    def _load_config(self, config_path=None):
        """Load configuration from JSON file."""
        if config_path is None:
            config_path = os.path.join(
                os.path.dirname(os.path.dirname(__file__)), 
                'app_config.json'
            )
        try:
            with open(config_path, 'r') as f:
                self._config = json.load(f)
            print(f"Configuration loaded from: {config_path}")
        except FileNotFoundError:
            raise ConfigurationError(f"Configuration file not found: {config_path}")
        except json.JSONDecodeError as e:
            raise ConfigurationError(f"Invalid JSON in configuration file: {str(e)}")
        except PermissionError:
            raise ConfigurationError(f"Permission denied reading configuration file: {config_path}")
        except Exception as e:
            raise ConfigurationError(f"Error loading configuration: {str(e)}")

    def get_connection_string(self):
        """Get database connection string."""
        if self._config is None:
            raise ConfigurationError("Configuration not loaded")
        conn_string = self._config.get('database', {}).get('CONNECTION_STRING', '')
        if not conn_string:
            raise ConfigurationError("DATABASE CONNECTION_STRING not configured in app_config.json")
        return conn_string

    @classmethod
    def get_instance(cls, config_path=None):
        """Get singleton instance."""
        return cls(config_path)
