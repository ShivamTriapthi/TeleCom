
from app.services import reference_data_service as service


class FakeCollection:
    def __init__(self):
        self.records = {}

    def replace_one(self, query, document, upsert=False):
        key, value = next(iter(query.items()))
        self.records[value] = document


def test_build_cell_site_map():
    cells = [
        {"cell_id": "CELL01", "site_id": "SITE01"},
        {"cell_id": "CELL02", "site_id": "SITE02"},
    ]

    result = service.build_cell_site_map(cells)

    assert result == {
        "CELL01": "SITE01",
        "CELL02": "SITE02",
    }


def test_duplicate_cell_id_rejected():
    cells = [
        {"cell_id": "CELL01", "site_id": "SITE01"},
        {"cell_id": "CELL01", "site_id": "SITE02"},
    ]

    try:
        service.build_cell_site_map(cells)
        assert False, "Expected ValueError"
    except ValueError:
        pass


def test_sync_reference_data(monkeypatch):
    cells = [
        {"cell_id": "CELL01", "site_id": "SITE01"},
    ]

    maintenance = [
        {
            "ticket": "TICKET01",
            "site_id": "SITE01",
            "start_ts": "2026-12-14T01:00:00+00:00",
            "end_ts": "2026-12-14T02:00:00+00:00",
        },
    ]

    monkeypatch.setattr(
        service,
        "load_reference_data",
        lambda: {
            "cells": cells,
            "maintenance": maintenance,
            "cell_site_map": {"CELL01": "SITE01"},
            "total_sites": 1,
            "skipped_maintenance_windows": 0,
        },
    )

    cell_collection = FakeCollection()
    maintenance_collection = FakeCollection()

    result = service.sync_reference_data({
        "cells": cell_collection,
        "maintenance_windows": maintenance_collection,
    })

    assert result["cells_upserted"] == 1
    assert result["maintenance_windows_upserted"] == 1
    assert "CELL01" in cell_collection.records
    assert "TICKET01" in maintenance_collection.records
