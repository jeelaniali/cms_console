# exceptions/cms_exceptions.py
# ============================================================
# Crime Management System - Custom Exception Hierarchy
# ============================================================


class CMSException(Exception):
    """Base exception for the Crime Management System."""

    def __init__(self, message: str = "An error occurred in CMS."):
        self.message = message
        super().__init__(self.message)

    def __str__(self) -> str:
        return self.message


class ValidationException(CMSException):
    """Raised when input validation fails."""

    def __init__(self, message: str = "Validation error."):
        super().__init__(message)


class DatabaseException(CMSException):
    """Raised when a database operation fails."""

    def __init__(self, message: str = "A database error occurred."):
        super().__init__(message)


class AuthenticationException(CMSException):
    """Raised when login credentials are invalid."""

    def __init__(self, message: str = "Authentication failed. Invalid credentials."):
        super().__init__(message)


class AuthorizationException(CMSException):
    """Raised when a user attempts an action they are not permitted to perform."""

    def __init__(self, message: str = "You are not authorized to perform this action."):
        super().__init__(message)


class UserNotFoundException(CMSException):
    """Raised when a requested user does not exist."""

    def __init__(self, message: str = "User not found."):
        super().__init__(message)


class OfficerNotFoundException(CMSException):
    """Raised when a requested officer does not exist."""

    def __init__(self, message: str = "Officer not found."):
        super().__init__(message)


class IncidentNotFoundException(CMSException):
    """Raised when a requested incident does not exist."""

    def __init__(self, message: str = "Incident not found."):
        super().__init__(message)
