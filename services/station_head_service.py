# services/station_head_service.py
# ============================================================
# Crime Management System - StationHead Service
# Thin wrapper; most admin logic lives in OfficerService
# and IncidentService. Keeps station_head_service.py as the
# facade the menu layer talks to.
# ============================================================

from dao.station_head_dao import StationHeadDAO
from services.officer_service import OfficerService
from services.incident_service import IncidentService
from utils.logger import get_logger

logger = get_logger(__name__)


class StationHeadService:
    """Facade for station head operations."""

    def __init__(self):
        self._station_head_dao = StationHeadDAO()
        self.officer_service = OfficerService()
        self.incident_service = IncidentService()
