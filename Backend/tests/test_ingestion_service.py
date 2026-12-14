
from app.services import ingestion_service


class FakeHandler:
    def __init__(self):
        self.closed = False

    def count(self):
        return 100

    def close(self):
        self.closed = True


def test_ingestion_service(monkeypatch):
    handler = FakeHandler()

    collections = {
        "kpi_readings": "fake_kpi_collection",
        "cells": "fake_cells_collection",
        "maintenance_windows": "fake_maintenance_collection",
        "incidents": "fake_incidents_collection",
    }

    monkeypatch.setattr(
        ingestion_service,
        "create_indexes",
        lambda: True,
    )

    monkeypatch.setattr(
        ingestion_service,
        "get_collections",
        lambda: collections,
    )

    monkeypatch.setattr(
        ingestion_service,
        "sync_reference_data",
        lambda cols: {
            "cells_upserted": 480,
            "maintenance_windows_upserted": 100,
            "skipped_maintenance_windows": 0,
            "total_sites": 100,
            "cell_site_map": {},
        },
    )

    monkeypatch.setattr(
        ingestion_service,
        "stage_kpi_file",
        lambda *args, **kwargs: handler,
    )

    monkeypatch.setattr(
        ingestion_service,
        "process_staged_readings",
        lambda *args, **kwargs: {
            "processed_readings": 100,
            "total_traffic_gb": 2.5,
            "average_prb": 30.0,
        },
    )

    result = ingestion_service.run_kpi_ingestion()

    assert result["status"] == "completed"
    assert result["input_unique_readings"] == 100
    assert result["reference_data"]["cells_upserted"] == 480
    assert result["reference_data"]["maintenance_windows_upserted"] == 100
    assert result["processing_summary"]["processed_readings"] == 100
    assert handler.closed is True
