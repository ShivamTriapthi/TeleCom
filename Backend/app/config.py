
import os
from pathlib import Path

from dotenv import load_dotenv

# Project root directory
BASE_DIR = Path(__file__).resolve().parents[1]
PROJECT_ROOT = BASE_DIR.parent

# Load environment variables
load_dotenv(PROJECT_ROOT / ".env")

# Application settings
APP_NAME = "Mobile Network Monitoring System"
APP_VERSION = "1.0.0"

# MongoDB settings
MONGODB_URL = os.getenv(
    "MONGODB_URL",
    "mongodb://localhost:27017"
)

DATABASE_NAME = os.getenv(
    "DATABASE_NAME",
    "telecom_monitoring"
)

# CSV file locations
DATA_DIR = PROJECT_ROOT / "data" / "raw"

KPI_FILE = DATA_DIR / "kpi_5min.csv"
CELLS_FILE = DATA_DIR / "cells.csv"
MAINTENANCE_FILE = DATA_DIR / "maintenance.csv"

# Pipeline settings
WORKER_COUNT = 4
LATE_DATA_HOURS = 2

# API settings
API_PREFIX = "/api/v1"
