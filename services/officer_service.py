# services/officer_service.py
# ============================================================
# Crime Management System - Officer Service
# ============================================================

from typing import List

from dao.officer_dao import OfficerDAO
from exceptions.cms_exceptions import ValidationException
from models.officer import Officer
from utils.logger import get_logger
from utils.password_utils import hash_password
from utils.validation import validate_non_empty, validate_password

logger = get_logger(__name__)


class OfficerService:
    """Business logic for officer management (used by Station Head)."""

    def __init__(self):
        self._officer_dao = OfficerDAO()

    def add_officer(
        self,
        name: str,
        rank_name: str,
        username: str,
        password: str,
    ) -> int:
        """
        Validate, hash password, and create a new officer.

        Returns
        -------
        int
            The new officer_id.

        Raises
        ------
        ValidationException
        DatabaseException
        """
        name = validate_non_empty(name, "Officer Name")
        rank_name = validate_non_empty(rank_name, "Rank")
        username = validate_non_empty(username, "Username")
        validate_password(password)

        if self._officer_dao.username_exists(username.strip()):
            raise ValidationException(
                f"Username '{username}' is already taken. Choose another."
            )

        hashed = hash_password(password)
        officer = Officer(
            officer_id=None,
            name=name,
            rank_name=rank_name,
            username=username.strip(),
            password_hash=hashed,
            active_cases=0,
        )
        new_id = self._officer_dao.create_officer(officer)
        logger.info("Officer added: ID=%s, username='%s'", new_id, username)
        return new_id

    def remove_officer(self, officer_id: int) -> None:
        """
        Delete an officer from the system.

        Raises
        ------
        OfficerNotFoundException
        DatabaseException
        """
        self._officer_dao.delete_officer(officer_id)
        logger.info("Officer ID=%s removed.", officer_id)

    def get_all_officers(self) -> List[Officer]:
        """Return all officers."""
        return self._officer_dao.find_all()

    def get_officer(self, officer_id: int) -> Officer:
        """Return a single officer by ID."""
        return self._officer_dao.find_by_id(officer_id)
