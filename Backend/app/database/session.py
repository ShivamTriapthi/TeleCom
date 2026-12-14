
from pymongo import ASCENDING

from app.database.connection import get_database


def get_collections():
    db = get_database()

    return {
        "cells": db["cells"],
        "kpi_readings": db["kpi_readings"],
        "maintenance_windows": db["maintenance_windows"],
        "incidents": db["incidents"],
    }


def create_indexes():
    collections = get_collections()

    collections["cells"].create_index(
        [("cell_id", ASCENDING)],
        unique=True,
    )

    collections["kpi_readings"].create_index(
        [
            ("cell_id", ASCENDING),
            ("ts", ASCENDING),
        ],
        unique=True,
    )

    collections["kpi_readings"].create_index(
        [("ts", ASCENDING)]
    )

    collections["incidents"].create_index(
        [
            ("cell_id", ASCENDING),
            ("start_ts", ASCENDING),
        ]
    )

    collections["maintenance_windows"].create_index(
        [("site_id", ASCENDING)]
    )

    return True
