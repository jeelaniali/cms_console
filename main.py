#!/usr/bin/env python3
# main.py
# ============================================================
# Crime Management System - Main Console Application
# Entry point: python main.py
# ============================================================

import sys
import os

# Ensure the project root is on the path when run from any directory.
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from dao.station_head_dao import StationHeadDAO
from exceptions.cms_exceptions import (
    CMSException,
    AuthenticationException,
    ValidationException,
)
from models.incident import INCIDENT_TYPES
from models.officer import Officer
from models.user import User
from models.station_head import StationHead
from services.auth_service import AuthService
from services.incident_service import IncidentService
from services.officer_service import OfficerService
from services.station_head_service import StationHeadService
from services.user_service import UserService
from utils.logger import get_logger
from utils.password_utils import hash_password

logger = get_logger(__name__)


# ==============================================================
# HELPERS
# ==============================================================

def _header(title: str) -> None:
    """Print a formatted section header."""
    width = 50
    print("\n" + "=" * width)
    print(f"  {title}")
    print("=" * width)


def _prompt(label: str, secret: bool = False) -> str:
    """
    Prompt the user for input.

    Parameters
    ----------
    label : str
    secret : bool
        If True, mask the input (getpass).
    """
    if secret:
        import getpass
        return getpass.getpass(f"  {label}: ")
    return input(f"  {label}: ").strip()


def _pause() -> None:
    """Wait for the user to press Enter."""
    input("\n  Press Enter to continue...")


def _get_int(prompt_text: str) -> int:
    """Read an integer from stdin; loop until valid."""
    while True:
        try:
            return int(input(f"  {prompt_text}: ").strip())
        except ValueError:
            print("  [!] Please enter a valid number.")


# ==============================================================
# DATABASE SEED
# ==============================================================

def _seed_station_head() -> None:
    """Insert the default admin account if the table is empty."""
    dao = StationHeadDAO()
    try:
        if dao.count() == 0:
            hashed = hash_password("admin123")
            dao.insert("admin", hashed)
            print("  [INFO] Default Station Head created: admin / admin123")
            logger.info("Default station head 'admin' seeded.")
    except CMSException as exc:
        logger.error("Seeding failed: %s", exc)


# ==============================================================
# USER FLOWS
# ==============================================================

def _register_user(user_service: UserService) -> None:
    """Collect registration details and create a new user."""
    _header("USER REGISTRATION")
    try:
        name = _prompt("Full Name")
        address = _prompt("Address")
        dob = _prompt("Date of Birth (DD-MM-YYYY)")
        aadhaar = _prompt("Aadhaar Number (12 digits)")
        pan = _prompt("PAN Number (e.g. ABCDE1234F)")
        email = _prompt("Email")
        password = _prompt("Password", secret=True)
        confirm = _prompt("Confirm Password", secret=True)

        if password != confirm:
            print("\n  [!] Passwords do not match. Please try again.")
            return

        new_id = user_service.register(name, address, dob, aadhaar, pan, email, password)
        print(f"\n  [✓] Registration successful! Your User ID is: {new_id}")
        logger.info("User registered successfully. ID=%s", new_id)

    except (ValidationException, CMSException) as exc:
        print(f"\n  [!] Registration failed: {exc}")
    except Exception as exc:
        logger.exception("Unexpected error during registration.")
        print(f"\n  [!] An unexpected error occurred. Please try again.")


def _user_menu(current_user: User, incident_service: IncidentService) -> None:
    """Interactive menu for a logged-in user."""
    while True:
        _header(f"USER DASHBOARD  |  Welcome, {current_user.name}")
        print("  1. Create Incident")
        print("  2. View My Incidents")
        print("  3. View Incident Details")
        print("  4. View Profile")
        print("  5. Logout")
        choice = _prompt("Choose an option")

        if choice == "1":
            _create_incident(current_user, incident_service)
        elif choice == "2":
            _view_my_incidents(current_user, incident_service)
        elif choice == "3":
            _view_incident_details(incident_service)
        elif choice == "4":
            current_user.display_details()
            _pause()
        elif choice == "5":
            print(f"\n  [✓] Logged out successfully. Goodbye, {current_user.name}!")
            logger.info("User '%s' logged out.", current_user.email)
            break
        else:
            print("  [!] Invalid option. Please enter 1–5.")


def _create_incident(current_user: User, incident_service: IncidentService) -> None:
    _header("CREATE INCIDENT")
    print("  Incident Types:")
    for key, label in INCIDENT_TYPES.items():
        print(f"    {key}. {label}")

    try:
        type_key = _prompt("Select Incident Type (1-4)")
        title = _prompt("Incident Title")
        print("  Description (press Enter twice to finish):")
        lines = []
        while True:
            line = input("    ")
            if line == "" and lines and lines[-1] == "":
                break
            lines.append(line)
        description = "\n".join(lines).strip()

        new_id = incident_service.create_incident(
            title, description, type_key, current_user.user_id
        )
        print(f"\n  [✓] Incident created successfully! Incident ID: {new_id}")
        logger.info("Incident ID=%s created by user ID=%s.", new_id, current_user.user_id)

    except (ValidationException, CMSException) as exc:
        print(f"\n  [!] {exc}")
    except Exception:
        logger.exception("Unexpected error creating incident.")
        print("  [!] An unexpected error occurred.")


def _view_my_incidents(current_user: User, incident_service: IncidentService) -> None:
    _header("MY INCIDENTS")
    try:
        incidents = incident_service.get_user_incidents(current_user.user_id)
        if not incidents:
            print("  No incidents found.")
        else:
            print(f"  {'ID':<6} {'Title':<32} {'Type':<17} {'Status':<12} {'Officer':<22} {'Date'}")
            print("  " + "-" * 110)
            for inc in incidents:
                inc.display_summary()
    except CMSException as exc:
        print(f"  [!] {exc}")
    _pause()


def _view_incident_details(incident_service: IncidentService) -> None:
    _header("INCIDENT DETAILS")
    try:
        inc_id = _get_int("Enter Incident ID")
        incident = incident_service.get_incident(inc_id)
        incident.display_details()
    except CMSException as exc:
        print(f"  [!] {exc}")
    _pause()


# ==============================================================
# OFFICER FLOWS
# ==============================================================

def _officer_menu(
    current_officer: Officer, incident_service: IncidentService
) -> None:
    while True:
        _header(f"OFFICER DASHBOARD  |  {current_officer.name} ({current_officer.rank_name})")
        print("  1. View Assigned Incidents")
        print("  2. View Incident Details")
        print("  3. Close Incident")
        print("  4. View Profile")
        print("  5. Logout")
        choice = _prompt("Choose an option")

        if choice == "1":
            _view_officer_incidents(current_officer, incident_service)
        elif choice == "2":
            _view_incident_details(incident_service)
        elif choice == "3":
            _officer_close_incident(current_officer, incident_service)
        elif choice == "4":
            current_officer.display_details()
            _pause()
        elif choice == "5":
            print(f"\n  [✓] Logged out. Goodbye, {current_officer.name}!")
            logger.info("Officer '%s' logged out.", current_officer.username)
            break
        else:
            print("  [!] Invalid option. Please enter 1–5.")


def _view_officer_incidents(
    current_officer: Officer, incident_service: IncidentService
) -> None:
    _header("MY ASSIGNED INCIDENTS")
    try:
        incidents = incident_service.get_officer_incidents(current_officer.officer_id)
        if not incidents:
            print("  No incidents assigned to you.")
        else:
            print(f"  {'ID':<6} {'Title':<32} {'Type':<17} {'Status':<12} {'Date'}")
            print("  " + "-" * 90)
            for inc in incidents:
                inc.display_summary()
    except CMSException as exc:
        print(f"  [!] {exc}")
    _pause()


def _officer_close_incident(
    current_officer: Officer, incident_service: IncidentService
) -> None:
    _header("CLOSE INCIDENT")
    # Show assigned active incidents first
    try:
        incidents = incident_service.get_officer_incidents(current_officer.officer_id)
        active = [i for i in incidents if i.status == "ACTIVE"]
        if not active:
            print("  You have no ACTIVE incidents to close.")
            _pause()
            return

        print("  Your ACTIVE Incidents:")
        for inc in active:
            inc.display_summary()

        inc_id = _get_int("\n  Enter Incident ID to close")
        confirm = _prompt(f"Confirm closing Incident ID {inc_id}? (yes/no)")
        if confirm.lower() != "yes":
            print("  [i] Operation cancelled.")
            _pause()
            return

        incident_service.close_incident(inc_id, current_officer.officer_id)
        print(f"  [✓] Incident ID={inc_id} closed successfully.")
        logger.info(
            "Incident ID=%s closed by Officer ID=%s.", inc_id, current_officer.officer_id
        )

    except CMSException as exc:
        print(f"  [!] {exc}")
    _pause()


# ==============================================================
# STATION HEAD FLOWS
# ==============================================================

def _station_head_menu(
    current_head: StationHead,
    sh_service: StationHeadService,
) -> None:
    while True:
        _header(f"STATION HEAD DASHBOARD  |  {current_head.username}")
        print("  1. Add Officer")
        print("  2. Remove Officer")
        print("  3. View All Officers")
        print("  4. View Officer Details")
        print("  5. View All Incidents")
        print("  6. Assign Incident")
        print("  7. Verify Closed Incident")
        print("  8. Logout")
        choice = _prompt("Choose an option")

        if choice == "1":
            _add_officer(sh_service.officer_service)
        elif choice == "2":
            _remove_officer(sh_service.officer_service)
        elif choice == "3":
            _view_all_officers(sh_service.officer_service)
        elif choice == "4":
            _view_officer_details(sh_service)
        elif choice == "5":
            _view_all_incidents(sh_service.incident_service)
        elif choice == "6":
            _assign_incident(sh_service)
        elif choice == "7":
            _verify_incident(sh_service.incident_service)
        elif choice == "8":
            print(f"\n  [✓] Logged out. Goodbye, {current_head.username}!")
            logger.info("Station Head '%s' logged out.", current_head.username)
            break
        else:
            print("  [!] Invalid option. Please enter 1–8.")


def _add_officer(officer_service: OfficerService) -> None:
    _header("ADD OFFICER")
    try:
        name = _prompt("Officer Name")
        rank = _prompt("Rank (e.g., Inspector, Sub-Inspector)")
        username = _prompt("Username")
        password = _prompt("Password", secret=True)
        confirm = _prompt("Confirm Password", secret=True)

        if password != confirm:
            print("  [!] Passwords do not match.")
            return

        new_id = officer_service.add_officer(name, rank, username, password)
        print(f"\n  [✓] Officer added successfully! Officer ID: {new_id}")

    except (ValidationException, CMSException) as exc:
        print(f"  [!] {exc}")
    _pause()


def _remove_officer(officer_service: OfficerService) -> None:
    _header("REMOVE OFFICER")
    try:
        # Show list first
        officers = officer_service.get_all_officers()
        if not officers:
            print("  No officers found.")
            _pause()
            return
        print(f"  {'ID':<6} {'Name':<25} {'Rank':<20} {'Active Cases'}")
        print("  " + "-" * 65)
        for off in officers:
            print(f"  {off.officer_id:<6} {off.name:<25} {off.rank_name:<20} {off.active_cases}")

        off_id = _get_int("\n  Enter Officer ID to remove")
        confirm = _prompt(f"Confirm removal of Officer ID {off_id}? (yes/no)")
        if confirm.lower() != "yes":
            print("  [i] Operation cancelled.")
            _pause()
            return

        officer_service.remove_officer(off_id)
        print(f"  [✓] Officer ID={off_id} removed successfully.")

    except CMSException as exc:
        print(f"  [!] {exc}")
    _pause()


def _view_all_officers(officer_service: OfficerService) -> None:
    _header("ALL OFFICERS")
    try:
        officers = officer_service.get_all_officers()
        if not officers:
            print("  No officers in the system.")
        else:
            print(f"  {'ID':<6} {'Name':<25} {'Rank':<20} {'Username':<20} {'Active Cases'}")
            print("  " + "-" * 80)
            for off in officers:
                print(
                    f"  {off.officer_id:<6} {off.name:<25} "
                    f"{off.rank_name:<20} {off.username:<20} {off.active_cases}"
                )
    except CMSException as exc:
        print(f"  [!] {exc}")
    _pause()


def _view_officer_details(sh_service: StationHeadService) -> None:
    _header("OFFICER DETAILS")
    try:
        off_id = _get_int("Enter Officer ID")
        officer = sh_service.officer_service.get_officer(off_id)
        officer.display_details()
        print("\n  Assigned Incidents:")
        incidents = sh_service.incident_service.get_officer_incidents(off_id)
        if not incidents:
            print("  None.")
        else:
            for inc in incidents:
                inc.display_summary()
    except CMSException as exc:
        print(f"  [!] {exc}")
    _pause()


def _view_all_incidents(incident_service: IncidentService) -> None:
    _header("ALL INCIDENTS")
    try:
        incidents = incident_service.get_all_incidents()
        if not incidents:
            print("  No incidents in the system.")
        else:
            print(
                f"  {'ID':<6} {'Title':<30} {'Type':<17} "
                f"{'Status':<12} {'Officer':<22} {'Date'}"
            )
            print("  " + "-" * 110)
            for inc in incidents:
                inc.display_summary()
    except CMSException as exc:
        print(f"  [!] {exc}")
    _pause()


def _assign_incident(sh_service: StationHeadService) -> None:
    _header("ASSIGN INCIDENT")
    try:
        unassigned = sh_service.incident_service.get_unassigned_incidents()
        if not unassigned:
            print("  No unassigned incidents (status = INITIATED).")
            _pause()
            return

        print("  Unassigned Incidents:")
        for inc in unassigned:
            inc.display_summary()

        print()
        officers = sh_service.officer_service.get_all_officers()
        if not officers:
            print("  No officers available to assign.")
            _pause()
            return

        print("  Available Officers:")
        print(f"  {'ID':<6} {'Name':<25} {'Rank':<20} {'Active Cases'}")
        print("  " + "-" * 65)
        for off in officers:
            print(
                f"  {off.officer_id:<6} {off.name:<25} "
                f"{off.rank_name:<20} {off.active_cases}"
            )

        inc_id = _get_int("\n  Enter Incident ID to assign")
        off_id = _get_int("  Enter Officer ID to assign to")

        sh_service.incident_service.assign_incident(inc_id, off_id)
        print(f"\n  [✓] Incident ID={inc_id} assigned to Officer ID={off_id}. Status → ACTIVE.")

    except CMSException as exc:
        print(f"  [!] {exc}")
    _pause()


def _verify_incident(incident_service: IncidentService) -> None:
    _header("VERIFY CLOSED INCIDENT")
    try:
        all_incidents = incident_service.get_all_incidents()
        closed = [i for i in all_incidents if i.status == "CLOSED"]
        if not closed:
            print("  No incidents with CLOSED status to verify.")
            _pause()
            return

        print("  CLOSED Incidents:")
        for inc in closed:
            inc.display_summary()

        inc_id = _get_int("\n  Enter Incident ID to verify")
        incident_service.verify_incident(inc_id)
        print(f"  [✓] Incident ID={inc_id} verified successfully. Status → VERIFIED.")

    except CMSException as exc:
        print(f"  [!] {exc}")
    _pause()


# ==============================================================
# MAIN MENU
# ==============================================================

def main() -> None:
    """Application entry point."""
    print("\n" + "=" * 50)
    print("      CRIME MANAGEMENT SYSTEM")
    print("      Initialising...")
    print("=" * 50)

    # Ensure logs directory exists (logger will also do this, but just in case)
    os.makedirs(os.path.join(os.path.dirname(__file__), "logs"), exist_ok=True)

    # Seed default admin if necessary
    _seed_station_head()

    # Initialise services (shared across the session)
    auth_service = AuthService()
    user_service = UserService()
    incident_service = IncidentService()
    sh_service = StationHeadService()

    while True:
        _header("CRIME MANAGEMENT SYSTEM  –  MAIN MENU")
        print("  1. Register User")
        print("  2. User Login")
        print("  3. Officer Login")
        print("  4. Station Head Login")
        print("  5. Exit")
        print()
        choice = _prompt("Choose an option")

        # ----------------------------------------------------------
        # 1. Register User
        # ----------------------------------------------------------
        if choice == "1":
            _register_user(user_service)

        # ----------------------------------------------------------
        # 2. User Login
        # ----------------------------------------------------------
        elif choice == "2":
            _header("USER LOGIN")
            try:
                email = _prompt("Email")
                password = _prompt("Password", secret=True)
                current_user = auth_service.login_user(email, password)
                print(f"\n  [✓] Welcome back, {current_user.name}!")
                _user_menu(current_user, incident_service)
            except AuthenticationException as exc:
                print(f"\n  [!] {exc}")
            except CMSException as exc:
                print(f"\n  [!] {exc}")
            except Exception:
                logger.exception("Unexpected error during user login.")
                print("  [!] An unexpected error occurred. Please try again.")

        # ----------------------------------------------------------
        # 3. Officer Login
        # ----------------------------------------------------------
        elif choice == "3":
            _header("OFFICER LOGIN")
            try:
                username = _prompt("Username")
                password = _prompt("Password", secret=True)
                current_officer = auth_service.login_officer(username, password)
                print(f"\n  [✓] Welcome, {current_officer.name} ({current_officer.rank_name})!")
                _officer_menu(current_officer, incident_service)
            except AuthenticationException as exc:
                print(f"\n  [!] {exc}")
            except CMSException as exc:
                print(f"\n  [!] {exc}")
            except Exception:
                logger.exception("Unexpected error during officer login.")
                print("  [!] An unexpected error occurred. Please try again.")

        # ----------------------------------------------------------
        # 4. Station Head Login
        # ----------------------------------------------------------
        elif choice == "4":
            _header("STATION HEAD LOGIN")
            try:
                username = _prompt("Username")
                password = _prompt("Password", secret=True)
                current_head = auth_service.login_station_head(username, password)
                print(f"\n  [✓] Welcome, Station Head {current_head.username}!")
                _station_head_menu(current_head, sh_service)
            except AuthenticationException as exc:
                print(f"\n  [!] {exc}")
            except CMSException as exc:
                print(f"\n  [!] {exc}")
            except Exception:
                logger.exception("Unexpected error during station head login.")
                print("  [!] An unexpected error occurred. Please try again.")

        # ----------------------------------------------------------
        # 5. Exit
        # ----------------------------------------------------------
        elif choice == "5":
            print("\n  Thank you for using the Crime Management System.")
            print("  Goodbye!\n")
            logger.info("Application exited by user.")
            sys.exit(0)

        else:
            print("  [!] Invalid option. Please enter 1–5.")


if __name__ == "__main__":
    main()
