
from app.pipeline.reference_csv_loader import load_cells, load_maintenance
from app.database.session import get_collections


def build_cell_site_map(cells: list[dict]) -> dict[str, str]:
    mapping = {}

    for cell in cells:
        cell_id = cell["cell_id"]
        site_id = cell["site_id"]

        if cell_id in mapping:
            raise ValueError(f"Duplicate cell_id: {cell_id}")

        mapping[cell_id] = site_id

    return mapping


def validate_maintenance_sites(
    maintenance: list[dict],
    known_sites: set[str],
) -> list[dict]:
    return [
        window
        for window in maintenance
        if window["site_id"] in known_sites
    ]


def load_reference_data() -> dict:
    cells = load_cells()
    maintenance = load_maintenance()

    cell_site_map = build_cell_site_map(cells)
    known_sites = set(cell_site_map.values())

    valid_maintenance = validate_maintenance_sites(
        maintenance,
        known_sites,
    )

    return {
        "cells": cells,
        "maintenance": valid_maintenance,
        "cell_site_map": cell_site_map,
        "total_cells": len(cells),
        "total_sites": len(known_sites),
        "total_maintenance_windows": len(valid_maintenance),
        "skipped_maintenance_windows": (
            len(maintenance) - len(valid_maintenance)
        ),
    }


def sync_reference_data(collections: dict | None = None) -> dict:
    data = load_reference_data()

    if collections is None:
        collections = get_collections()

    cells_collection = collections["cells"]
    maintenance_collection = collections["maintenance_windows"]

    for cell in data["cells"]:
        cells_collection.replace_one(
            {"cell_id": cell["cell_id"]},
            cell,
            upsert=True,
        )

    for window in data["maintenance"]:
        maintenance_collection.replace_one(
            {"ticket": window["ticket"]},
            window,
            upsert=True,
        )

    return {
        "cells_upserted": len(data["cells"]),
        "maintenance_windows_upserted": len(data["maintenance"]),
        "skipped_maintenance_windows": data[
            "skipped_maintenance_windows"
        ],
        "total_sites": data["total_sites"],
        "cell_site_map": data["cell_site_map"],
    }
