
import csv
import json
from pathlib import Path
from datetime import datetime, timezone
from pymongo import UpdateOne

from app.config import KPI_FILE
from app.database.session import get_collections
from app.pipeline.data_validator import validate_row
from app.detection import incident_detector
from app.services.incident_service import run_incident_detection


BASE_DIR = Path(__file__).resolve().parent
LATE_FILE = BASE_DIR.parent / "data" / "raw" / "kpi_late.csv"
RECEIPT_FILE = BASE_DIR / "change_request_receipt.json"


def read_late_rows():
    latest_by_key = {}
    input_count = 0

    with open(LATE_FILE, "r", newline="", encoding="utf-8-sig") as file:
        reader = csv.DictReader(file)

        for raw in reader:
            input_count += 1
            row = validate_row(raw)
            key = (row["cell_id"], row["ts"])

            previous = latest_by_key.get(key)

            if previous is None or row["ingest_seq"] > previous["ingest_seq"]:
                latest_by_key[key] = row

    return input_count, list(latest_by_key.values())


def apply_late_rows(collection, rows):
    inserted = 0
    replaced = 0
    ignored = 0
    affected_cells = set()

    for row in rows:
        key = {
            "cell_id": row["cell_id"],
            "ts": row["ts"],
        }

        existing = collection.find_one(
            key,
            {"_id": 1, "ingest_seq": 1},
        )

        if existing is not None:
            old_seq = int(existing.get("ingest_seq", -1))

            if row["ingest_seq"] <= old_seq:
                ignored += 1
                continue

            collection.update_one(
                {"_id": existing["_id"]},
                {"$set": row},
            )
            replaced += 1

        else:
            collection.insert_one(row)
            inserted += 1

        affected_cells.add(row["cell_id"])

    return inserted, replaced, ignored, affected_cells


def recalculate_traffic(collection, affected_cells):
    operations = []
    readings_recalculated = 0

    for cell_id in sorted(affected_cells):
        cursor = collection.find(
            {"cell_id": cell_id},
            {
                "_id": 1,
                "ts": 1,
                "dl_bytes_total": 1,
            },
        ).sort("ts", 1)

        previous_counter = None

        for row in cursor:
            current_counter = int(row["dl_bytes_total"])

            if previous_counter is None:
                traffic_bytes = 0
            elif current_counter < previous_counter:
                traffic_bytes = current_counter
            else:
                traffic_bytes = current_counter - previous_counter

            previous_counter = current_counter

            operations.append(
                UpdateOne(
                    {"_id": row["_id"]},
                    {
                        "$set": {
                            "traffic_bytes": traffic_bytes,
                            "traffic_gb": traffic_bytes / 1_000_000_000,
                        }
                    },
                )
            )

            readings_recalculated += 1

            if len(operations) >= 1000:
                collection.bulk_write(operations, ordered=False)
                operations.clear()

    if operations:
        collection.bulk_write(operations, ordered=False)

    return readings_recalculated


def main():
    if not LATE_FILE.exists():
        raise FileNotFoundError(f"Late CSV not found: {LATE_FILE}")

    if incident_detector.MIN_DOWN_INTERVALS != 3:
        raise RuntimeError(
            "Set MIN_DOWN_INTERVALS = 3 in incident_detector.py first."
        )

    print("[1/5] Reading late CSV...", flush=True)
    input_count, late_rows = read_late_rows()

    print(f"Late CSV rows: {input_count}", flush=True)
    print(f"Unique late readings: {len(late_rows)}", flush=True)

    collections = get_collections()
    readings_collection = collections["kpi_readings"]

    print("[2/5] Applying R1 (highest ingest_seq wins)...", flush=True)

    inserted, replaced, ignored, affected_cells = apply_late_rows(
        readings_collection,
        late_rows,
    )

    print(f"Inserted: {inserted}", flush=True)
    print(f"Replaced: {replaced}", flush=True)
    print(f"Ignored: {ignored}", flush=True)
    print(f"Affected cells: {len(affected_cells)}", flush=True)

    print("[3/5] Recalculating affected-cell traffic...", flush=True)

    recalculated = recalculate_traffic(
        readings_collection,
        affected_cells,
    )

    print(f"Traffic readings recalculated: {recalculated}", flush=True)

    print("[4/5] Rebuilding incidents with 3-interval rule...", flush=True)

    incident_summary = run_incident_detection(collections)

    print("[5/5] Generating change request receipt...", flush=True)

    total_readings = readings_collection.count_documents({})

    receipt = {
        "handover_ref": "NOC-7676",
        "change_request": "late_data_and_three_interval_incidents",
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "late_data": {
            "input_rows": input_count,
            "unique_late_readings": len(late_rows),
            "inserted_readings": inserted,
            "replaced_readings": replaced,
            "ignored_readings": ignored,
            "affected_cells": len(affected_cells),
            "traffic_readings_recalculated": recalculated,
        },
        "incident_rule": {
            "minimum_consecutive_down_intervals": 3,
            **incident_summary,
        },
        "database": {
            "total_clean_readings": total_readings,
        },
        "A6_late_rows_applied": inserted + replaced,
        "A7_unplanned_incidents_after_change": (
            incident_summary["unplanned_incidents"]
        ),
    }

    with open(RECEIPT_FILE, "w", encoding="utf-8") as file:
        json.dump(receipt, file, indent=4)

    print("\nCHANGE REQUEST COMPLETED", flush=True)
    print(json.dumps(receipt, indent=4), flush=True)
    print(f"\nReceipt saved: {RECEIPT_FILE}", flush=True)


if __name__ == "__main__":
    main()
