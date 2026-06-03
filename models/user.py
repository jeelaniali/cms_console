# models/user.py
# ============================================================
# Crime Management System - User Model
# Demonstrates: Inheritance (Person → User)
#               Encapsulation (__password_hash)
#               Polymorphism (display_details override)
# ============================================================

from datetime import date
from typing import Optional

from models.person import Person


class User(Person):
    """
    Represents a registered citizen who can report incidents.

    Inherits from ``Person`` (Inheritance).
    Uses private attribute ``__password_hash`` (Encapsulation).
    Overrides ``display_details`` (Polymorphism).
    """

    def __init__(
        self,
        user_id: Optional[int],
        name: str,
        address: str,
        dob: date,
        age: int,
        aadhaar: str,
        pan: str,
        email: str,
        password_hash: str,
    ):
        super().__init__(name)                    # Calls Person.__init__
        self.__user_id: Optional[int] = user_id
        self.__address: str = address
        self.__dob: date = dob
        self.__age: int = age
        self.__aadhaar: str = aadhaar
        self.__pan: str = pan
        self.__email: str = email
        self.__password_hash: str = password_hash  # Private - Encapsulation

    # ------------------------------------------------------------------
    # Properties (controlled read access to private attributes)
    # ------------------------------------------------------------------

    @property
    def user_id(self) -> Optional[int]:
        return self.__user_id

    @property
    def address(self) -> str:
        return self.__address

    @property
    def dob(self) -> date:
        return self.__dob

    @property
    def age(self) -> int:
        return self.__age

    @property
    def aadhaar(self) -> str:
        return self.__aadhaar

    @property
    def pan(self) -> str:
        return self.__pan

    @property
    def email(self) -> str:
        return self.__email

    @property
    def password_hash(self) -> str:
        """Password hash – never expose plaintext."""
        return self.__password_hash

    # ------------------------------------------------------------------
    # Abstract method implementations (Polymorphism)
    # ------------------------------------------------------------------

    def display_details(self) -> None:
        """Print user details to the console."""
        print("\n" + "=" * 50)
        print("          USER PROFILE")
        print("=" * 50)
        print(f"  User ID  : {self.__user_id}")
        print(f"  Name     : {self._name}")
        print(f"  Email    : {self.__email}")
        print(f"  Address  : {self.__address}")
        print(f"  DOB      : {self.__dob.strftime('%d-%m-%Y')}")
        print(f"  Age      : {self.__age} years")
        print(f"  Aadhaar  : {'*' * 8 + self.__aadhaar[-4:]}")
        print(f"  PAN      : {self.__pan}")
        print("=" * 50)

    def get_role(self) -> str:
        return "USER"

    def __repr__(self) -> str:
        return f"User(id={self.__user_id}, name='{self._name}', email='{self.__email}')"
