# dao/user_dao.py
# ============================================================
# Crime Management System - UserDAO
# Responsible for all CRUD operations on the users table.
# No business logic here – only database interactions.
# ============================================================

from datetime import date
from typing import Optional

from mysql.connector import Error as MySQLError

from dao.db_connection import get_connection
from exceptions.cms_exceptions import DatabaseException, UserNotFoundException
from models.user import User
from utils.logger import get_logger

logger = get_logger(__name__)


class UserDAO:
    """Data Access Object for the ``users`` table."""

    # ------------------------------------------------------------------
    # CREATE
    # ------------------------------------------------------------------

    def create_user(self, user: User) -> int:
        """
        Insert a new user into the database.

        Parameters
        ----------
        user : User
            The User object to persist (user_id should be None).

        Returns
        -------
        int
            The auto-generated user_id of the newly inserted row.

        Raises
        ------
        DatabaseException
        """
        query = (
            "INSERT INTO users (name, address, dob, age, aadhaar, pan, email, password_hash) "
            "VALUES (%s, %s, %s, %s, %s, %s, %s, %s)"
        )
        params = (
            user.name,
            user.address,
            user.dob,
            user.age,
            user.aadhaar,
            user.pan,
            user.email,
            user.password_hash,
        )
        connection = None
        try:
            connection = get_connection()
            cursor = connection.cursor()
            cursor.execute(query, params)
            connection.commit()
            new_id = cursor.lastrowid
            logger.info("User created with ID=%s, email='%s'", new_id, user.email)
            return new_id
        except MySQLError as exc:
            if connection:
                connection.rollback()
            logger.error("Error creating user: %s", exc)
            raise DatabaseException(f"Failed to create user: {exc}")
        finally:
            if connection and connection.is_connected():
                cursor.close()
                connection.close()

    # ------------------------------------------------------------------
    # READ
    # ------------------------------------------------------------------

    def find_by_email(self, email: str) -> Optional[User]:
        """
        Retrieve a user by email address.

        Returns None if not found (does not raise).
        """
        query = (
            "SELECT user_id, name, address, dob, age, aadhaar, pan, email, password_hash "
            "FROM users WHERE email = %s"
        )
        connection = None
        try:
            connection = get_connection()
            cursor = connection.cursor()
            cursor.execute(query, (email,))
            row = cursor.fetchone()
            if row:
                return self._row_to_user(row)
            return None
        except MySQLError as exc:
            logger.error("Error finding user by email: %s", exc)
            raise DatabaseException(f"Database error: {exc}")
        finally:
            if connection and connection.is_connected():
                cursor.close()
                connection.close()

    def find_by_id(self, user_id: int) -> User:
        """
        Retrieve a user by primary key.

        Raises
        ------
        UserNotFoundException
            If no user with the given ID exists.
        """
        query = (
            "SELECT user_id, name, address, dob, age, aadhaar, pan, email, password_hash "
            "FROM users WHERE user_id = %s"
        )
        connection = None
        try:
            connection = get_connection()
            cursor = connection.cursor()
            cursor.execute(query, (user_id,))
            row = cursor.fetchone()
            if row:
                return self._row_to_user(row)
            raise UserNotFoundException(f"No user found with ID={user_id}.")
        except MySQLError as exc:
            logger.error("Error finding user by ID: %s", exc)
            raise DatabaseException(f"Database error: {exc}")
        finally:
            if connection and connection.is_connected():
                cursor.close()
                connection.close()

    def email_exists(self, email: str) -> bool:
        """Return True if the email is already registered."""
        query = "SELECT COUNT(*) FROM users WHERE email = %s"
        connection = None
        try:
            connection = get_connection()
            cursor = connection.cursor()
            cursor.execute(query, (email,))
            count = cursor.fetchone()[0]
            return count > 0
        except MySQLError as exc:
            logger.error("Error checking email existence: %s", exc)
            raise DatabaseException(f"Database error: {exc}")
        finally:
            if connection and connection.is_connected():
                cursor.close()
                connection.close()

    # ------------------------------------------------------------------
    # Internal helper
    # ------------------------------------------------------------------

    @staticmethod
    def _row_to_user(row: tuple) -> User:
        """Map a database row tuple to a User object."""
        (user_id, name, address, dob, age, aadhaar, pan, email, password_hash) = row
        return User(
            user_id=user_id,
            name=name,
            address=address,
            dob=dob,
            age=age,
            aadhaar=aadhaar,
            pan=pan,
            email=email,
            password_hash=password_hash,
        )
