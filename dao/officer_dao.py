# dao/officer_dao.py
# ============================================================
# Crime Management System - OfficerDAO
# ============================================================

from typing import List, Optional

from mysql.connector import Error as MySQLError

from dao.db_connection import get_connection
from exceptions.cms_exceptions import DatabaseException, OfficerNotFoundException
from models.officer import Officer
from utils.logger import get_logger

logger = get_logger(__name__)


class OfficerDAO:
    """Data Access Object for the ``officers`` table."""

    # ------------------------------------------------------------------
    # CREATE
    # ------------------------------------------------------------------

    def create_officer(self, officer: Officer) -> int:
        """Insert a new officer and return the generated officer_id."""
        query = (
            "INSERT INTO officers (name, rank_name, username, password_hash, active_cases) "
            "VALUES (%s, %s, %s, %s, %s)"
        )
        params = (
            officer.name,
            officer.rank_name,
            officer.username,
            officer.password_hash,
            officer.active_cases,
        )
        connection = None
        try:
            connection = get_connection()
            cursor = connection.cursor()
            cursor.execute(query, params)
            connection.commit()
            new_id = cursor.lastrowid
            logger.info("Officer created with ID=%s, username='%s'", new_id, officer.username)
            return new_id
        except MySQLError as exc:
            if connection:
                connection.rollback()
            logger.error("Error creating officer: %s", exc)
            raise DatabaseException(f"Failed to create officer: {exc}")
        finally:
            if connection and connection.is_connected():
                cursor.close()
                connection.close()

    # ------------------------------------------------------------------
    # READ
    # ------------------------------------------------------------------

    def find_by_username(self, username: str) -> Optional[Officer]:
        """Return an Officer by username, or None if not found."""
        query = (
            "SELECT officer_id, name, rank_name, username, password_hash, active_cases "
            "FROM officers WHERE username = %s"
        )
        connection = None
        try:
            connection = get_connection()
            cursor = connection.cursor()
            cursor.execute(query, (username,))
            row = cursor.fetchone()
            return self._row_to_officer(row) if row else None
        except MySQLError as exc:
            logger.error("Error finding officer by username: %s", exc)
            raise DatabaseException(f"Database error: {exc}")
        finally:
            if connection and connection.is_connected():
                cursor.close()
                connection.close()

    def find_by_id(self, officer_id: int) -> Officer:
        """Return an Officer by primary key. Raises OfficerNotFoundException."""
        query = (
            "SELECT officer_id, name, rank_name, username, password_hash, active_cases "
            "FROM officers WHERE officer_id = %s"
        )
        connection = None
        try:
            connection = get_connection()
            cursor = connection.cursor()
            cursor.execute(query, (officer_id,))
            row = cursor.fetchone()
            if row:
                return self._row_to_officer(row)
            raise OfficerNotFoundException(f"No officer found with ID={officer_id}.")
        except MySQLError as exc:
            logger.error("Error finding officer by ID: %s", exc)
            raise DatabaseException(f"Database error: {exc}")
        finally:
            if connection and connection.is_connected():
                cursor.close()
                connection.close()

    def find_all(self) -> List[Officer]:
        """Return all officers ordered by officer_id."""
        query = (
            "SELECT officer_id, name, rank_name, username, password_hash, active_cases "
            "FROM officers ORDER BY officer_id"
        )
        connection = None
        try:
            connection = get_connection()
            cursor = connection.cursor()
            cursor.execute(query)
            return [self._row_to_officer(row) for row in cursor.fetchall()]
        except MySQLError as exc:
            logger.error("Error fetching all officers: %s", exc)
            raise DatabaseException(f"Database error: {exc}")
        finally:
            if connection and connection.is_connected():
                cursor.close()
                connection.close()

    def username_exists(self, username: str) -> bool:
        """Return True if username is already taken."""
        query = "SELECT COUNT(*) FROM officers WHERE username = %s"
        connection = None
        try:
            connection = get_connection()
            cursor = connection.cursor()
            cursor.execute(query, (username,))
            return cursor.fetchone()[0] > 0
        except MySQLError as exc:
            raise DatabaseException(f"Database error: {exc}")
        finally:
            if connection and connection.is_connected():
                cursor.close()
                connection.close()

    # ------------------------------------------------------------------
    # UPDATE
    # ------------------------------------------------------------------

    def update_active_cases(self, officer_id: int, active_cases: int) -> None:
        """Update the active_cases count for a given officer."""
        query = "UPDATE officers SET active_cases = %s WHERE officer_id = %s"
        connection = None
        try:
            connection = get_connection()
            cursor = connection.cursor()
            cursor.execute(query, (max(0, active_cases), officer_id))
            connection.commit()
            logger.debug("Officer ID=%s active_cases set to %s", officer_id, active_cases)
        except MySQLError as exc:
            if connection:
                connection.rollback()
            logger.error("Error updating active_cases: %s", exc)
            raise DatabaseException(f"Database error: {exc}")
        finally:
            if connection and connection.is_connected():
                cursor.close()
                connection.close()

    # ------------------------------------------------------------------
    # DELETE
    # ------------------------------------------------------------------

    def delete_officer(self, officer_id: int) -> None:
        """Delete an officer by primary key."""
        # Verify existence first
        self.find_by_id(officer_id)   # raises OfficerNotFoundException if missing

        query = "DELETE FROM officers WHERE officer_id = %s"
        connection = None
        try:
            connection = get_connection()
            cursor = connection.cursor()
            cursor.execute(query, (officer_id,))
            connection.commit()
            logger.info("Officer ID=%s deleted.", officer_id)
        except MySQLError as exc:
            if connection:
                connection.rollback()
            logger.error("Error deleting officer: %s", exc)
            raise DatabaseException(f"Failed to delete officer: {exc}")
        finally:
            if connection and connection.is_connected():
                cursor.close()
                connection.close()

    # ------------------------------------------------------------------
    # Internal helper
    # ------------------------------------------------------------------

    @staticmethod
    def _row_to_officer(row: tuple) -> Officer:
        (officer_id, name, rank_name, username, password_hash, active_cases) = row
        return Officer(
            officer_id=officer_id,
            name=name,
            rank_name=rank_name,
            username=username,
            password_hash=password_hash,
            active_cases=active_cases,
        )
