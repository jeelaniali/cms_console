# services/user_service.py
# ============================================================
# Crime Management System - User Service
# Business logic for user registration and profile retrieval.
# ============================================================

from dao.user_dao import UserDAO
from exceptions.cms_exceptions import ValidationException
from models.user import User
from utils.logger import get_logger
from utils.password_utils import hash_password
from utils.validation import (
    validate_aadhaar,
    validate_dob,
    validate_email,
    validate_non_empty,
    validate_pan,
    validate_password,
    calculate_age,
)

logger = get_logger(__name__)


class UserService:
    """Encapsulates all user-related business operations."""

    def __init__(self):
        self._user_dao = UserDAO()

    def register(
        self,
        name: str,
        address: str,
        dob_str: str,
        aadhaar: str,
        pan: str,
        email: str,
        password: str,
    ) -> int:
        """
        Validate inputs, hash the password, and persist a new User.

        Returns
        -------
        int
            The newly created user_id.

        Raises
        ------
        ValidationException
        DatabaseException
        """
        # --- Validate each field ---
        name = validate_non_empty(name, "Name")
        address = validate_non_empty(address, "Address")
        dob = validate_dob(dob_str)
        age = calculate_age(dob)
        validate_aadhaar(aadhaar)
        validate_pan(pan)
        validate_email(email)
        validate_password(password)

        email = email.strip().lower()

        # --- Business rule: email must be unique ---
        if self._user_dao.email_exists(email):
            raise ValidationException(
                f"An account with email '{email}' already exists. Please login."
            )

        # --- Hash password before storing ---
        hashed = hash_password(password)

        user = User(
            user_id=None,
            name=name,
            address=address,
            dob=dob,
            age=age,
            aadhaar=aadhaar.strip(),
            pan=pan.strip().upper(),
            email=email,
            password_hash=hashed,
        )
        new_id = self._user_dao.create_user(user)
        logger.info("New user registered: ID=%s, email='%s'", new_id, email)
        return new_id

    def get_user(self, user_id: int) -> User:
        """Retrieve a user by ID (delegates to DAO)."""
        return self._user_dao.find_by_id(user_id)
