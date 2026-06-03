# models/person.py
# ============================================================
# Crime Management System - Abstract Base Class: Person
# Demonstrates: Abstraction (ABC + abstractmethod)
# ============================================================

from abc import ABC, abstractmethod


class Person(ABC):
    """
    Abstract base class representing a person in the system.

    Enforces all subclasses (User, Officer, StationHead) to implement
    ``display_details()``, demonstrating abstraction and polymorphism.
    """

    def __init__(self, name: str):
        # Protected attribute - accessible in subclasses
        self._name: str = name

    @property
    def name(self) -> str:
        """Public read-only access to the person's name."""
        return self._name

    @abstractmethod
    def display_details(self) -> None:
        """
        Print the person's details to the console.
        Each subclass must provide its own implementation (Polymorphism).
        """
        ...

    @abstractmethod
    def get_role(self) -> str:
        """Return the role identifier string for this person."""
        ...
