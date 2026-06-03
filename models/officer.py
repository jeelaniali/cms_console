# models/officer.py
# ============================================================
# Crime Management System - Officer Model
# Demonstrates: Inheritance (Person → Officer)
#               Encapsulation (__password_hash)
#               Polymorphism (display_details override)
# ============================================================

from typing import Optional

from models.person import Person


class Officer(Person):
    """
    Represents a police officer who investigates incidents.

    Inherits from ``Person`` (Inheritance).
    Overrides ``display_details`` with officer-specific output (Polymorphism).
    """

    def __init__(
        self,
        officer_id: Optional[int],
        name: str,
        rank_name: str,
        username: str,
        password_hash: str,
        active_cases: int = 0,
    ):
        super().__init__(name)
        self.__officer_id: Optional[int] = officer_id
        self.__rank_name: str = rank_name
        self.__username: str = username
        self.__password_hash: str = password_hash   # Encapsulation
        self.__active_cases: int = active_cases

    # ------------------------------------------------------------------
    # Properties
    # ------------------------------------------------------------------

    @property
    def officer_id(self) -> Optional[int]:
        return self.__officer_id

    @property
    def rank_name(self) -> str:
        return self.__rank_name

    @property
    def username(self) -> str:
        return self.__username

    @property
    def password_hash(self) -> str:
        return self.__password_hash

    @property
    def active_cases(self) -> int:
        return self.__active_cases

    @active_cases.setter
    def active_cases(self, value: int) -> None:
        """Allow service layer to update active case count."""
        self.__active_cases = max(0, value)

    # ------------------------------------------------------------------
    # Abstract method implementations (Polymorphism)
    # ------------------------------------------------------------------

    def display_details(self) -> None:
        """Print officer details to the console."""
        print("\n" + "=" * 50)
        print("        OFFICER PROFILE")
        print("=" * 50)
        print(f"  Officer ID   : {self.__officer_id}")
        print(f"  Name         : {self._name}")
        print(f"  Rank         : {self.__rank_name}")
        print(f"  Username     : {self.__username}")
        print(f"  Active Cases : {self.__active_cases}")
        print("=" * 50)

    def get_role(self) -> str:
        return "OFFICER"

    def __repr__(self) -> str:
        return (
            f"Officer(id={self.__officer_id}, name='{self._name}', "
            f"rank='{self.__rank_name}', username='{self.__username}')"
        )
