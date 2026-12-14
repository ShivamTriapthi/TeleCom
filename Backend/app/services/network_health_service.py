def build_network_health_summary(
    cells_collection,
    readings_collection,
    incidents_collection,
):
    total_cells = cells_collection.count_documents({})

    total_readings = readings_collection.count_documents({})

    unplanned_incidents = incidents_collection.count_documents({
        "classification": "unplanned"
    })

    planned_incidents = incidents_collection.count_documents({
        "classification": "planned"
    })

    return {
        "total_cells": total_cells,
        "total_readings": total_readings,
        "planned_incidents": planned_incidents,
        "unplanned_incidents": unplanned_incidents,
    }