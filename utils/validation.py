# utils/validation.py
# ============================================================
# Crime Management System - Input Validation Helpers
# ============================================================

import re
from datetime import date, datetime

from exceptions.cms_exceptions import ValidationException
from utils.logger import get_logger

logger = get_logger(__name__)

# Pre-compiled regular expressions
_AADHAAR_RE = re.compile(r"^\d{12}$")
_PAN_RE = re.compile(r"^[A-Z]{5}\d{4}[A-Z]$")
_EMAIL_RE = re.compile(r"^[\w\.\+\-]+@[\w\-]+\.[a-z]{2,}$", re.IGNORECASE)
_PASSWORD_RE = re.compile(
    r"^(?=.*[a-z])(?=.*\d).{8,}$"
)


def validate_aadhaar(aadhaar: str) -> None:
    """
    Validate that aadhaar is exactly 12 digits.

    Raises
    ------
    ValidationException
    """
    if not _AADHAAR_RE.match(aadhaar.strip()):
        raise ValidationException(
            "Aadhaar must be exactly 12 digits (numbers only)."
        )


def validate_pan(pan: str) -> None:
    """
    Validate PAN format: ABCDE1234F (5 uppercase letters, 4 digits, 1 uppercase letter).

    Raises
    ------
    ValidationException
    """
    if not _PAN_RE.match(pan.strip().upper()):
        raise ValidationException(
            "PAN must be in the format ABCDE1234F "
            "(5 uppercase letters, 4 digits, 1 uppercase letter)."
        )


def validate_email(email: str) -> None:
    """
    Validate email format.

    Raises
    ------
    ValidationException
    """
    if not _EMAIL_RE.match(email.strip()):
        raise ValidationException("Invalid email address format.")


def validate_password(password: str) -> None:
    """
    Validate password strength.

    Requirements
    ------------
    * Minimum 8 characters
    * At least one lowercase letter
    * At least one digit

    Raises
    ------
    ValidationException
    """
    if not _PASSWORD_RE.match(password):
        raise ValidationException(
            "Password must be at least 8 characters and contain at least one "
            "lowercase letter and one digit."
        )


def validate_dob(dob_str: str) -> date:
    """
    Parse and validate date of birth string (DD-MM-YYYY).

    Returns
    -------
    date
        Parsed date object.

    Raises
    ------
    ValidationException
    """
    try:
        dob = datetime.strptime(dob_str.strip(), "%d-%m-%Y").date()
    except ValueError:
        raise ValidationException(
            "Date of birth must be in DD-MM-YYYY format (e.g., 15-08-1995)."
        )
    if dob >= date.today():
        raise ValidationException("Date of birth must be in the past.")
    return dob


def calculate_age(dob: date) -> int:
    """
    Calculate age in years from a date of birth.

    Parameters
    ----------
    dob : date

    Returns
    -------
    int
    """
    today = date.today()
    age = today.year - dob.year - (
        (today.month, today.day) < (dob.month, dob.day)
    )
    return age


def validate_non_empty(value: str, field_name: str) -> str:
    """
    Ensure a string field is not blank.

    Returns
    -------
    str
        Stripped string.

    Raises
    ------
    ValidationException
    """
    stripped = value.strip() if value else ""
    if not stripped:
        raise ValidationException(f"{field_name} cannot be empty.")
    return stripped
