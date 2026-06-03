# services/incident_service.py
# ============================================================
# Crime Management System - Incident Service
# Handles all incident business logic and status transitions.
# ============================================================

from datetime import datetime
from typing import List

from dao.incident_dao import IncidentDAO
from dao.officer_dao import OfficerDAO
from exceptions.cms_exceptions import (
    CMSException,
    IncidentNotFoundException,
    ValidationException,
)
from models.incident import (
    Incident,
    INCIDENT_TYPES,
    STATUS_TRANSITIONS,
)
from utils.logger import get_logger
from utils.validation import validate_non_empty

logger = get_logger(__name__)


class IncidentService:
    """All incident-related business logic."""

    def __init__(self):
        self._incident_dao = IncidentDAO()
        self._officer_dao = OfficerDAO()

    # ------------------------------------------------------------------
    # CREATE
    # ------------------------------------------------------------------

    def create_incident(
        self,
        title: str,
        description: str,
        incident_type_key: str,
        user_id: int,
    ) -> int:
        """
        Validate and persist a new incident with status INITIATED.

        Parameters
        ----------
        title : str
        description : str
        incident_type_key : str
            Key in INCIDENT_TYPES dict ("1"–"4").
        user_id : int

        Returns
        -------
        int
            The new incident_id.

        Raises
        ------
        ValidationException
        """
        title = validate_non_empty(title, "Title")
        description = validate_non_empty(description, "Description")

        if incident_type_key not in INCIDENT_TYPES:
            raise ValidationException("Invalid incident type selected.")

        incident_type = INCIDENT_TYPES[incident_type_key]

        incident = Incident(
            incident_id=None,
            title=title,
            description=description,
            incident_type=incident_type,
            status="INITIATED",
            reported_date=datetime.now(),
            user_id=user_id,
            officer_id=None,
        )
        new_id = self._incident_dao.create_incident(incident)
        logger.info(
            "Incident created: ID=%s, title='%s', user_id=%s",
            new_id, title, user_id,
        )
        return new_id

    # ------------------------------------------------------------------
    # READ
    # ------------------------------------------------------------------

    def get_user_incidents(self, user_id: int) -> List[Incident]:
        return self._incident_dao.find_by_user(user_id)

    def get_officer_incidents(self, officer_id: int) -> List[Incident]:
        return self._incident_dao.find_by_officer(officer_id)

    def get_all_incidents(self) -> List[Incident]:
        return self._incident_dao.find_all()

    def get_unassigned_incidents(self) -> List[Incident]:
        return self._incident_dao.find_unassigned()

    def get_incident(self, incident_id: int) -> Incident:
        return self._incident_dao.find_by_id(incident_id)

    # ------------------------------------------------------------------
    # STATUS TRANSITIONS
    # ------------------------------------------------------------------

    def _validate_transition(
        self, incident: Incident, target_status: str
    ) -> None:
        """
        Enforce the status state-machine.

        Raises
        ------
        CMSException
            If the transition is not allowed.
        """
        allowed = STATUS_TRANSITIONS.get(incident.status, set())
        if target_status not in allowed:
            raise CMSException(
                f"Invalid status transition: {incident.status} → {target_status}. "
                f"Allowed transitions from '{incident.status}': {allowed or 'none'}."
            )

    def close_incident(self, incident_id: int, officer_id: int) -> None:
        """
        Officer closes an ACTIVE incident → CLOSED.

        Raises
        ------
        CMSException   – if transition is invalid
        CMSException   – if incident is not assigned to this officer
        """
        incident = self._incident_dao.find_by_id(incident_id)

        if incident.officer_id != officer_id:
            raise CMSException(
                "You can only close incidents that are assigned to you."
            )
        self._validate_transition(incident, "CLOSED")
        self._incident_dao.update_status(incident_id, "CLOSED")
        logger.info(
            "Incident ID=%s closed by Officer ID=%s.", incident_id, officer_id
        )

    def assign_incident(self, incident_id: int, officer_id: int) -> None:
        """
        Station Head assigns an INITIATED incident to an officer → ACTIVE.

        Also increments the officer's active_cases counter.

        Raises
        ------
        CMSException
        """
        incident = self._incident_dao.find_by_id(incident_id)
        self._validate_transition(incident, "ACTIVE")

        if incident.officer_id is not None:
            raise CMSException(
                f"Incident ID={incident_id} is already assigned to Officer ID={incident.officer_id}."
            )

        # Verify officer exists
        officer = self._officer_dao.find_by_id(officer_id)

        self._incident_dao.assign_officer(incident_id, officer_id)

        # Increment active cases
        new_count = officer.active_cases + 1
        self._officer_dao.update_active_cases(officer_id, new_count)

        logger.info(
            "Incident ID=%s assigned to Officer ID=%s (active_cases → %s).",
            incident_id, officer_id, new_count,
        )

    def verify_incident(self, incident_id: int) -> None:
        """
        Station Head verifies a CLOSED incident → VERIFIED.

        Also decrements the officer's active_cases counter.

        Raises
        ------
        CMSException
        """
        incident = self._incident_dao.find_by_id(incident_id)
        self._validate_transition(incident, "VERIFIED")

        self._incident_dao.update_status(incident_id, "VERIFIED")

        # Decrement officer active cases
        if incident.officer_id:
            officer = self._officer_dao.find_by_id(incident.officer_id)
            new_count = max(0, officer.active_cases - 1)
            self._officer_dao.update_active_cases(incident.officer_id, new_count)
            logger.info(
                "Officer ID=%s active_cases decremented to %s after verification.",
                incident.officer_id, new_count,
            )

        logger.info("Incident ID=%s verified by Station Head.", incident_id)
