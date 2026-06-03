# models/incident.py
# ============================================================
# Crime Management System - Incident Model
# ============================================================

from datetime import datetime
from typing import Optional


# Valid status values and their allowed transitions
VALID_STATUSES = {"INITIATED", "ACTIVE", "CLOSED", "VERIFIED"}
STATUS_TRANSITIONS = {
    "INITIATED": {"ACTIVE"},
    "ACTIVE":    {"CLOSED"},
    "CLOSED":    {"VERIFIED"},
    "VERIFIED":  set(),          # Terminal state
}

# Supported incident types
INCIDENT_TYPES = {
    "1": "Theft",
    "2": "Murder",
    "3": "Missing Person",
    "4": "Report Abuse",
}


class Incident:
    """
    Represents a crime incident in the system.

    Encapsulates all incident data and enforces the status transition rules.
    """

    def __init__(
        self,
        incident_id: Optional[int],
        title: str,
        description: str,
        incident_type: str,
        status: str,
        reported_date: datetime,
        user_id: int,
        officer_id: Optional[int] = None,
        user_name: Optional[str] = None,
        officer_name: Optional[str] = None,
    ):
        self.__incident_id: Optional[int] = incident_id
        self.__title: str = title
        self.__description: str = description
        self.__incident_type: str = incident_type
        self.__status: str = status
        self.__reported_date: datetime = reported_date
        self.__user_id: int = user_id
        self.__officer_id: Optional[int] = officer_id
        # Denormalised display fields (populated by JOIN queries)
        self.user_name: Optional[str] = user_name
        self.officer_name: Optional[str] = officer_name

    # ------------------------------------------------------------------
    # Properties
    # ------------------------------------------------------------------

    @property
    def incident_id(self) -> Optional[int]:
        return self.__incident_id

    @property
    def title(self) -> str:
        return self.__title

    @property
    def description(self) -> str:
        return self.__description

    @property
    def incident_type(self) -> str:
        return self.__incident_type

    @property
    def status(self) -> str:
        return self.__status

    @status.setter
    def status(self, new_status: str) -> None:
        self.__status = new_status

    @property
    def reported_date(self) -> datetime:
        return self.__reported_date

    @property
    def user_id(self) -> int:
        return self.__user_id

    @property
    def officer_id(self) -> Optional[int]:
        return self.__officer_id

    @officer_id.setter
    def officer_id(self, value: Optional[int]) -> None:
        self.__officer_id = value

    # ------------------------------------------------------------------
    # Display helpers
    # ------------------------------------------------------------------

    def display_summary(self) -> None:
        """Print a one-line summary row."""
        officer_display = self.officer_name if self.officer_name else "Unassigned"
        date_str = self.__reported_date.strftime("%d-%m-%Y %H:%M")
        print(
            f"  [{self.__incident_id:>4}] {self.__title:<30} "
            f"Type: {self.__incident_type:<15} "
            f"Status: {self.__status:<10} "
            f"Officer: {officer_display:<20} "
            f"Date: {date_str}"
        )

    def display_details(self) -> None:
        """Print full incident details."""
        officer_display = self.officer_name if self.officer_name else "Unassigned"
        print("\n" + "=" * 60)
        print("            INCIDENT DETAILS")
        print("=" * 60)
        print(f"  Incident ID    : {self.__incident_id}")
        print(f"  Title          : {self.__title}")
        print(f"  Type           : {self.__incident_type}")
        print(f"  Status         : {self.__status}")
        print(f"  Reported Date  : {self.__reported_date.strftime('%d-%m-%Y %H:%M:%S')}")
        print(f"  Reported By    : {self.user_name or self.__user_id}")
        print(f"  Assigned To    : {officer_display}")
        print(f"  Description    :")
        print(f"    {self.__description}")
        print("=" * 60)

    def __repr__(self) -> str:
        return (
            f"Incident(id={self.__incident_id}, title='{self.__title}', "
            f"status='{self.__status}')"
        )
