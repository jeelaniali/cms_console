# services/auth_service.py
# ============================================================
# Crime Management System - Authentication Service
# All authentication business logic lives here.
# ============================================================

from typing import Optional, Union

from dao.user_dao import UserDAO
from dao.officer_dao import OfficerDAO
from dao.station_head_dao import StationHeadDAO
from exceptions.cms_exceptions import AuthenticationException
from models.user import User
from models.officer import Officer
from models.station_head import StationHead
from utils.logger import get_logger
from utils.password_utils import verify_password

logger = get_logger(__name__)


class AuthService:
    """Handles login authentication for all three roles."""

    def __init__(self):
        self._user_dao = UserDAO()
        self._officer_dao = OfficerDAO()
        self._station_head_dao = StationHeadDAO()

    def login_user(self, email: str, password: str) -> User:
        """
        Authenticate a citizen user by email and password.

        Returns
        -------
        User
            The authenticated User object.

        Raises
        ------
        AuthenticationException
            If credentials are invalid.
        """
        user = self._user_dao.find_by_email(email.strip().lower())
        if user is None or not verify_password(password, user.password_hash):
            logger.warning("Failed user login attempt for email='%s'", email)
            raise AuthenticationException(
                "Invalid email or password. Please try again."
            )
        logger.info("User '%s' logged in successfully.", email)
        return user

    def login_officer(self, username: str, password: str) -> Officer:
        """
        Authenticate a police officer by username and password.

        Raises
        ------
        AuthenticationException
        """
        officer = self._officer_dao.find_by_username(username.strip())
        if officer is None or not verify_password(password, officer.password_hash):
            logger.warning("Failed officer login attempt for username='%s'", username)
            raise AuthenticationException(
                "Invalid username or password. Please try again."
            )
        logger.info("Officer '%s' logged in successfully.", username)
        return officer

    def login_station_head(self, username: str, password: str) -> StationHead:
        """
        Authenticate the station head by username and password.

        Raises
        ------
        AuthenticationException
        """
        head = self._station_head_dao.find_by_username(username.strip())
        if head is None or not verify_password(password, head.password_hash):
            logger.warning("Failed station head login attempt for username='%s'", username)
            raise AuthenticationException(
                "Invalid credentials for Station Head login."
            )
        logger.info("Station Head '%s' logged in successfully.", username)
        return head
