# utils/password_utils.py
# ============================================================
# Crime Management System - bcrypt Password Utilities
# ============================================================

import bcrypt

from utils.logger import get_logger

logger = get_logger(__name__)


def hash_password(plain_password: str) -> str:
    """
    Hash a plaintext password using bcrypt.

    Parameters
    ----------
    plain_password : str
        The user-supplied password in plain text.

    Returns
    -------
    str
        The bcrypt hash as a UTF-8 string suitable for database storage.
    """
    salt = bcrypt.gensalt(rounds=12)
    hashed = bcrypt.hashpw(plain_password.encode("utf-8"), salt)
    return hashed.decode("utf-8")


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """
    Verify a plaintext password against a bcrypt hash.

    Parameters
    ----------
    plain_password : str
        The password entered by the user.
    hashed_password : str
        The bcrypt hash retrieved from the database.

    Returns
    -------
    bool
        True if the password matches, False otherwise.
    """
    try:
        return bcrypt.checkpw(
            plain_password.encode("utf-8"),
            hashed_password.encode("utf-8"),
        )
    except Exception as exc:
        logger.error("Password verification error: %s", exc)
        return False
