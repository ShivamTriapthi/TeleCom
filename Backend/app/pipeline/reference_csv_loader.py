import csv
from datetime import datetime, timedelta, timezone
from pathlib import Path

from app.config import DATA_DIR
from app.models.reference_data import CellReference, MaintenanceWindow


def load_cells(path: Path | None = None) -> list[dict]:
    path = path or DATA_DIR / "cells.csv"
    records = []

    with open(path, encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)
        required = {
            "cell_id", "site_id", "cluster", "vendor",
            "band_mhz", "status", "decommissioned_at"
        }

        if not required.issubset(set(reader.fieldnames or [])):
            raise ValueError("Invalid cells.csv headers")

        for row in reader:
            cell = CellReference(
                cell_id=row["cell_id"].strip(),
                site_id=row["site_id"].strip(),
                cluster=row["cluster"].strip(),
                vendor=row["vendor"].strip(),
                band_mhz=int(row["band_mhz"]),
                status=row["status"].strip().lower(),
                decommissioned_at=(
                    datetime.fromisoformat(
                        row["decommissioned_at"].strip().replace("Z", "+00:00")
                    )
                    if row["decommissioned_at"].strip()
                    else None
                ),
            )
            records.append(cell.model_dump())

    return records


def parse_ist(value: str) -> datetime:
    local_time = datetime.strptime(value.strip(), "%Y-%m-%d %H:%M")
    return (local_time - timedelta(hours=5, minutes=30)).replace(
        tzinfo=timezone.utc
    )


def load_maintenance(path: Path | None = None) -> list[dict]:
    path = path or DATA_DIR / "maintenance.csv"
    records = []

    with open(path, encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)
        required = {"ticket", "site_id", "activity", "start_ist", "end_ist"}

        if not required.issubset(set(reader.fieldnames or [])):
            raise ValueError("Invalid maintenance.csv headers")

        for row in reader:
            start = parse_ist(row["start_ist"])
            end = parse_ist(row["end_ist"])

            if end <= start:
                raise ValueError(
                    f"Invalid maintenance interval: {row['ticket']}"
                )

            maintenance = MaintenanceWindow(
                ticket=row["ticket"].strip(),
                site_id=row["site_id"].strip(),
                activity=row["activity"].strip(),
                start_ts=start,
                end_ts=end,
            )
            records.append(maintenance.model_dump())

    return records