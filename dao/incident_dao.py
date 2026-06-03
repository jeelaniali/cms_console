# dao/incident_dao.py
# ============================================================
# Crime Management System - IncidentDAO
# ============================================================

from datetime import datetime
from typing import List, Optional

from mysql.connector import Error as MySQLError

from dao.db_connection import get_connection
from exceptions.cms_exceptions import DatabaseException, IncidentNotFoundException
from models.incident import Incident
from utils.logger import get_logger

logger = get_logger(__name__)


class IncidentDAO:
    """Data Access Object for the ``incidents`` table."""

    # ------------------------------------------------------------------
    # CREATE
    # ------------------------------------------------------------------

    def create_incident(self, incident: Incident) -> int:
        """Insert a new incident and return its generated ID."""
        query = (
            "INSERT INTO incidents "
            "(title, description, incident_type, status, reported_date, user_id, officer_id) "
            "VALUES (%s, %s, %s, %s, %s, %s, %s)"
        )
        params = (
            incident.title,
            incident.description,
            incident.incident_type,
            incident.status,
            incident.reported_date,
            incident.user_id,
            incident.officer_id,
        )
        connection = None
        try:
            connection = get_connection()
            cursor = connection.cursor()
            cursor.execute(query, params)
            connection.commit()
            new_id = cursor.lastrowid
            logger.info(
                "Incident created ID=%s, title='%s', user_id=%s",
                new_id, incident.title, incident.user_id,
            )
            return new_id
        except MySQLError as exc:
            if connection:
                connection.rollback()
            logger.error("Error creating incident: %s", exc)
            raise DatabaseException(f"Failed to create incident: {exc}")
        finally:
            if connection and connection.is_connected():
                cursor.close()
                connection.close()

    # ------------------------------------------------------------------
    # READ
    # ------------------------------------------------------------------

    def find_by_id(self, incident_id: int) -> Incident:
        """Return an Incident by primary key. Raises IncidentNotFoundException."""
        query = self._base_select() + " WHERE i.incident_id = %s"
        connection = None
        try:
            connection = get_connection()
            cursor = connection.cursor()
            cursor.execute(query, (incident_id,))
            row = cursor.fetchone()
            if row:
                return self._row_to_incident(row)
            raise IncidentNotFoundException(f"No incident found with ID={incident_id}.")
        except MySQLError as exc:
            logger.error("Error finding incident by ID: %s", exc)
            raise DatabaseException(f"Database error: {exc}")
        finally:
            if connection and connection.is_connected():
                cursor.close()
                connection.close()

    def find_by_user(self, user_id: int) -> List[Incident]:
        """Return all incidents reported by a specific user."""
        query = self._base_select() + " WHERE i.user_id = %s ORDER BY i.reported_date DESC"
        connection = None
        try:
            connection = get_connection()
            cursor = connection.cursor()
            cursor.execute(query, (user_id,))
            return [self._row_to_incident(row) for row in cursor.fetchall()]
        except MySQLError as exc:
            logger.error("Error fetching incidents by user: %s", exc)
            raise DatabaseException(f"Database error: {exc}")
        finally:
            if connection and connection.is_connected():
                cursor.close()
                connection.close()

    def find_by_officer(self, officer_id: int) -> List[Incident]:
        """Return all incidents assigned to a specific officer."""
        query = (
            self._base_select()
            + " WHERE i.officer_id = %s ORDER BY i.reported_date DESC"
        )
        connection = None
        try:
            connection = get_connection()
            cursor = connection.cursor()
            cursor.execute(query, (officer_id,))
            return [self._row_to_incident(row) for row in cursor.fetchall()]
        except MySQLError as exc:
            raise DatabaseException(f"Database error: {exc}")
        finally:
            if connection and connection.is_connected():
                cursor.close()
                connection.close()

    def find_all(self) -> List[Incident]:
        """Return all incidents, most recent first."""
        query = self._base_select() + " ORDER BY i.reported_date DESC"
        connection = None
        try:
            connection = get_connection()
            cursor = connection.cursor()
            cursor.execute(query)
            return [self._row_to_incident(row) for row in cursor.fetchall()]
        except MySQLError as exc:
            raise DatabaseException(f"Database error: {exc}")
        finally:
            if connection and connection.is_connected():
                cursor.close()
                connection.close()

    def find_unassigned(self) -> List[Incident]:
        """Return all incidents with status = INITIATED and no officer assigned."""
        query = (
            self._base_select()
            + " WHERE i.status = 'INITIATED' AND i.officer_id IS NULL "
            "ORDER BY i.reported_date ASC"
        )
        connection = None
        try:
            connection = get_connection()
            cursor = connection.cursor()
            cursor.execute(query)
            return [self._row_to_incident(row) for row in cursor.fetchall()]
        except MySQLError as exc:
            raise DatabaseException(f"Database error: {exc}")
        finally:
            if connection and connection.is_connected():
                cursor.close()
                connection.close()

    # ------------------------------------------------------------------
    # UPDATE
    # ------------------------------------------------------------------

    def update_status(self, incident_id: int, new_status: str) -> None:
        """Update only the status column of an incident."""
        query = "UPDATE incidents SET status = %s WHERE incident_id = %s"
        connection = None
        try:
            connection = get_connection()
            cursor = connection.cursor()
            cursor.execute(query, (new_status, incident_id))
            connection.commit()
            logger.info("Incident ID=%s status updated to '%s'", incident_id, new_status)
        except MySQLError as exc:
            if connection:
                connection.rollback()
            raise DatabaseException(f"Failed to update incident status: {exc}")
        finally:
            if connection and connection.is_connected():
                cursor.close()
                connection.close()

    def assign_officer(self, incident_id: int, officer_id: int) -> None:
        """Assign an officer to an incident and set status to ACTIVE."""
        query = (
            "UPDATE incidents SET officer_id = %s, status = 'ACTIVE' "
            "WHERE incident_id = %s"
        )
        connection = None
        try:
            connection = get_connection()
            cursor = connection.cursor()
            cursor.execute(query, (officer_id, incident_id))
            connection.commit()
            logger.info(
                "Incident ID=%s assigned to Officer ID=%s, status -> ACTIVE",
                incident_id, officer_id,
            )
        except MySQLError as exc:
            if connection:
                connection.rollback()
            raise DatabaseException(f"Failed to assign officer to incident: {exc}")
        finally:
            if connection and connection.is_connected():
                cursor.close()
                connection.close()

    # ------------------------------------------------------------------
    # Helpers
    # ------------------------------------------------------------------

    @staticmethod
    def _base_select() -> str:
        """Base SELECT with LEFT JOINs for user and officer names."""
        return (
            "SELECT i.incident_id, i.title, i.description, i.incident_type, "
            "       i.status, i.reported_date, i.user_id, i.officer_id, "
            "       u.name AS user_name, o.name AS officer_name "
            "FROM incidents i "
            "LEFT JOIN users    u ON i.user_id    = u.user_id "
            "LEFT JOIN officers o ON i.officer_id = o.officer_id"
        )

    @staticmethod
    def _row_to_incident(row: tuple) -> Incident:
        (
            incident_id, title, description, incident_type,
            status, reported_date, user_id, officer_id,
            user_name, officer_name,
        ) = row
        # MySQL may return reported_date as a datetime or string
        if isinstance(reported_date, str):
            reported_date = datetime.strptime(reported_date, "%Y-%m-%d %H:%M:%S")
        return Incident(
            incident_id=incident_id,
            title=title,
            description=description,
            incident_type=incident_type,
            status=status,
            reported_date=reported_date,
            user_id=user_id,
            officer_id=officer_id,
            user_name=user_name,
            officer_name=officer_name,
        )
