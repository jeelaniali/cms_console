# models/station_head.py
# ============================================================
# Crime Management System - StationHead Model
# Demonstrates: Inheritance (Person → StationHead)
#               Encapsulation (__password_hash)
#               Polymorphism (display_details override)
# ============================================================

from typing import Optional

from models.person import Person


class StationHead(Person):
    """
    Represents the station head / administrator of the system.

    Inherits from ``Person`` (Inheritance).
    Has the highest level of system authority.
    """

    def __init__(
        self,
        head_id: Optional[int],
        username: str,
        password_hash: str,
    ):
        # StationHead does not have a separate "name" column –
        # we use the username as the display name.
        super().__init__(username)
        self.__head_id: Optional[int] = head_id
        self.__username: str = username
        self.__password_hash: str = password_hash  # Encapsulation

    # ------------------------------------------------------------------
    # Properties
    # ------------------------------------------------------------------

    @property
    def head_id(self) -> Optional[int]:
        return self.__head_id

    @property
    def username(self) -> str:
        return self.__username

    @property
    def password_hash(self) -> str:
        return self.__password_hash

    # ------------------------------------------------------------------
    # Abstract method implementations (Polymorphism)
    # ------------------------------------------------------------------

    def display_details(self) -> None:
        """Print station head details to the console."""
        print("\n" + "=" * 50)
        print("       STATION HEAD PROFILE")
        print("=" * 50)
        print(f"  Head ID  : {self.__head_id}")
        print(f"  Username : {self.__username}")
        print(f"  Role     : Station Head (Admin)")
        print("=" * 50)

    def get_role(self) -> str:
        return "STATION_HEAD"

    def __repr__(self) -> str:
        return f"StationHead(id={self.__head_id}, username='{self.__username}')"
