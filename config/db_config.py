"""
Database configuration module.
Reads MySQL connection parameters from environment variables.
"""

import os
from dotenv import load_dotenv

# Load .env file from project root
load_dotenv(os.path.join(os.path.dirname(os.path.dirname(__file__)), '.env'))


def get_db_config() -> dict:
    """
    Returns a dictionary of MySQL connection parameters
    loaded from environment variables.
    """
    return {
        'host': os.getenv('DB_HOST', 'localhost'),
        'port': int(os.getenv('DB_PORT', '3306')),
        'user': os.getenv('DB_USER', 'root'),
        'password': os.getenv('DB_PASSWORD', ''),
        'database': os.getenv('DB_NAME', 'gambling_app'),
    }


def get_db_name() -> str:
    """Returns just the database name."""
    return os.getenv('DB_NAME', 'gambling_app')
