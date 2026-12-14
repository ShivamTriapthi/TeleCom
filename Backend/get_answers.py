
import json

from app.database.session import get_collections
from app.detection.traffic_analyzer import calculate_traffic
from app.detection.sleeping_baseline import detect_sleeping_cells
from app.services.incident_service import run_incident_detection


collections = get_collections()
readings_collection = collections["kpi_readings"]
incidents_collection = collections["incidents"]

# Fetch required data
readings = list(
    readings_collection.find(
        {},
        {
            "_id": 0,
            "cell_id": 1,
            "ts": 1,
            "avail_sec": 1,
            "prb_util": 1,
            "traffic_bytes": 1,
            "traffic_gb": 1,
            "dl_bytes_total": 1,
        },
    )
)

# A1: Clean readings
a1 = len(readings)

# A2: Total traffic
if readings and all("traffic_bytes" in row for row in readings):
    total_bytes = sum(
        int(row.get("traffic_bytes") or 0)
        for row in readings
    )
else:
    traffic_rows = calculate_traffic(readings)
    total_bytes = sum(row["traffic_bytes"] for row in traffic_rows)

a2 = total_bytes / 1_000_000_000

# A3: Recalculate incidents using saved readings
incident_summary = run_incident_detection(collections)

a3 = incidents_collection.count_documents({
    "classification": "unplanned"
})

# A4: Mean PRB
prb_values = [
    float(row["prb_util"])
    for row in readings
    if row.get("prb_util") is not None
    and str(row["prb_util"]).strip() != ""
]

a4 = sum(prb_values) / len(prb_values) if prb_values else 0

# A5: Sleeping cells
sleeping_readings = []

for row in readings:
    item = row.copy()

    if item.get("traffic_gb") is None:
        item["traffic_gb"] = (
            float(item.get("traffic_bytes") or 0) / 1_000_000_000
        )

    sleeping_readings.append(item)

sleeping_cells = detect_sleeping_cells(sleeping_readings)

a5 = sorted(set(
    item["cell_id"] for item in sleeping_cells
))

answers = {
    "A1_clean_readings": a1,
    "A2_total_traffic_GB": round(a2, 2),
    "A3_unplanned_incidents": a3,
    "A4_mean_PRB_percent": round(a4, 2),
    "A5_sleeping_cell_ids": ",".join(a5),
    "A5_sleeping_cell_count": len(a5),
    "incident_summary": incident_summary,
}

print("\n========== FINAL ANSWERS ==========")
print(json.dumps(answers, indent=2))
print("===================================")
