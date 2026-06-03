# dao/db_connection.py
# ============================================================
# Crime Management System - Database Connection Manager
# ============================================================

import mysql.connector
from mysql.connector import Error as MySQLError

from exceptions.cms_exceptions import DatabaseException
from utils.logger import get_logger

logger = get_logger(__name__)

# ---------------------------------------------------------------
# DATABASE CONFIGURATION
# Update these values to match your MySQL installation.
# ---------------------------------------------------------------
DB_CONFIG = {
    "host": "localhost",
    "port": 3306,
    "user": "root",          # <-- change if needed
    "password": "9789968521",      # <-- change to your MySQL root password
    "database": "cms_db",
    "autocommit": False,
    "charset": "utf8mb4",
    "use_unicode": True,
    "connection_timeout": 10,
}


def get_connection():
    """
    Open and return a new MySQL database connection.

    Returns
    -------
    mysql.connector.connection.MySQLConnection

    Raises
    ------
    DatabaseException
        If the connection cannot be established.
    """
    try:
        connection = mysql.connector.connect(**DB_CONFIG)
        if connection.is_connected():
            logger.debug("Database connection established.")
            return connection
    except MySQLError as exc:
        logger.error("Failed to connect to database: %s", exc)
        raise DatabaseException(
            f"Unable to connect to the database. "
            f"Please check your MySQL configuration. Details: {exc}"
        )
