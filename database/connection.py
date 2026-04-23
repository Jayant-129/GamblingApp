"""
MySQL connection helper module.
Provides connection creation and context manager support.
Uses mysql-connector-python — NO ORM.
"""

import mysql.connector
from mysql.connector import Error
from config.db_config import get_db_config, get_db_name


def get_connection(use_database: bool = True):
    """
    Returns a MySQL connection using credentials from .env.

    Args:
        use_database: If True, connects to the configured database.
                      If False, connects without selecting a database
                      (useful for CREATE DATABASE).
    """
    config = get_db_config()
    if not use_database:
        config.pop('database', None)

    try:
        connection = mysql.connector.connect(**config)
        return connection
    except Error as e:
        print(f"[ERROR] Failed to connect to MySQL: {e}")
        raise


def execute_query(query: str, params: tuple = None, fetch: bool = False,
                  fetch_one: bool = False, commit: bool = True):
    """
    Execute a single SQL query.

    Args:
        query: SQL query string.
        params: Optional tuple of parameters for parameterized queries.
        fetch: If True, return all rows.
        fetch_one: If True, return a single row.
        commit: If True, commit after execution.

    Returns:
        Query results if fetch/fetch_one, else lastrowid.
    """
    connection = None
    cursor = None
    try:
        connection = get_connection()
        cursor = connection.cursor(dictionary=True)
        cursor.execute(query, params)

        if fetch:
            result = cursor.fetchall()
        elif fetch_one:
            result = cursor.fetchone()
        else:
            if commit:
                connection.commit()
            result = cursor.lastrowid

        return result

    except Error as e:
        if connection and commit:
            connection.rollback()
        print(f"[ERROR] Query execution failed: {e}")
        raise
    finally:
        if cursor:
            cursor.close()
        if connection and connection.is_connected():
            connection.close()


def execute_transaction(queries: list):
    """
    Execute multiple queries inside a single transaction.

    Args:
        queries: List of (query_string, params_tuple) pairs.

    Returns:
        List of lastrowid for each query.
    """
    connection = None
    cursor = None
    try:
        connection = get_connection()
        connection.autocommit = False
        cursor = connection.cursor(dictionary=True)

        results = []
        for query, params in queries:
            cursor.execute(query, params)
            results.append(cursor.lastrowid)

        connection.commit()
        return results

    except Error as e:
        if connection:
            connection.rollback()
        print(f"[ERROR] Transaction failed: {e}")
        raise
    finally:
        if cursor:
            cursor.close()
        if connection and connection.is_connected():
            connection.close()
