# dao/station_head_dao.py
# ============================================================
# Crime Management System - StationHeadDAO
# ============================================================

from typing import Optional

from mysql.connector import Error as MySQLError

from dao.db_connection import get_connection
from exceptions.cms_exceptions import DatabaseException
from models.station_head import StationHead
from utils.logger import get_logger

logger = get_logger(__name__)


class StationHeadDAO:
    """Data Access Object for the ``station_head`` table."""

    def find_by_username(self, username: str) -> Optional[StationHead]:
        """Return a StationHead by username, or None if not found."""
        query = (
            "SELECT head_id, username, password_hash "
            "FROM station_head WHERE username = %s"
        )
        connection = None
        try:
            connection = get_connection()
            cursor = connection.cursor()
            cursor.execute(query, (username,))
            row = cursor.fetchone()
            if row:
                return StationHead(
                    head_id=row[0],
                    username=row[1],
                    password_hash=row[2],
                )
            return None
        except MySQLError as exc:
            logger.error("Error finding station head by username: %s", exc)
            raise DatabaseException(f"Database error: {exc}")
        finally:
            if connection and connection.is_connected():
                cursor.close()
                connection.close()

    def count(self) -> int:
        """Return the number of station head records (used for seeding)."""
        query = "SELECT COUNT(*) FROM station_head"
        connection = None
        try:
            connection = get_connection()
            cursor = connection.cursor()
            cursor.execute(query)
            return cursor.fetchone()[0]
        except MySQLError as exc:
            raise DatabaseException(f"Database error: {exc}")
        finally:
            if connection and connection.is_connected():
                cursor.close()
                connection.close()

    def insert(self, username: str, password_hash: str) -> None:
        """Insert a station head record (used during initial seeding)."""
        query = "INSERT INTO station_head (username, password_hash) VALUES (%s, %s)"
        connection = None
        try:
            connection = get_connection()
            cursor = connection.cursor()
            cursor.execute(query, (username, password_hash))
            connection.commit()
            logger.info("Station head '%s' seeded.", username)
        except MySQLError as exc:
            if connection:
                connection.rollback()
            raise DatabaseException(f"Failed to seed station head: {exc}")
        finally:
            if connection and connection.is_connected():
                cursor.close()
                connection.close()
