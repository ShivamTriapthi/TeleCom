
from app.services import incident_service


class FakeCollection:
    def __init__(self, documents=None):
        self.documents = documents or []
        self.deleted = False
        self.inserted = []

    def find(self, query, projection=None):
        return self.documents

    def delete_many(self, query):
        self.deleted = True

    def insert_many(self, documents):
        self.inserted.extend(documents)


def test_run_incident_detection(monkeypatch):
    readings = [
        {
            "cell_id": "CELL01",
            "ts": "2026-12-14T10:00:00+00:00",
            "avail_sec": 0,
        },
        {
            "cell_id": "CELL01",
            "ts": "2026-12-14T10:05:00+00:00",
            "avail_sec": 0,
        },
    ]

    kpi_collection = FakeCollection(readings)
    incident_collection = FakeCollection()

    collections = {
        "kpi_readings": kpi_collection,
        "incidents": incident_collection,
    }

    monkeypatch.setattr(
        incident_service,
        "load_reference_data",
        lambda: {
            "cell_site_map": {"CELL01": "SITE01"},
            "maintenance": [],
        },
    )

    expected_incidents = [
        {
            "site_id": "SITE01",
            "start_ts": "2026-12-14T10:00:00+00:00",
            "end_ts": "2026-12-14T10:05:00+00:00",
            "cell_ids": ["CELL01"],
            "classification": "unplanned",
        }
    ]

    monkeypatch.setattr(
        incident_service,
        "run_incident_pipeline",
        lambda **kwargs: expected_incidents,
    )

    result = incident_service.run_incident_detection(collections)

    assert result["readings_checked"] == 2
    assert result["incidents_detected"] == 1
    assert result["unplanned_incidents"] == 1
    assert result["planned_incidents"] == 0
    assert incident_collection.deleted is True
    assert incident_collection.inserted == expected_incidents


def test_empty_incidents_clear_old_snapshot(monkeypatch):
    incident_collection = FakeCollection()

    collections = {
        "kpi_readings": FakeCollection([]),
        "incidents": incident_collection,
    }

    monkeypatch.setattr(
        incident_service,
        "load_reference_data",
        lambda: {
            "cell_site_map": {},
            "maintenance": [],
        },
    )

    monkeypatch.setattr(
        incident_service,
        "run_incident_pipeline",
        lambda **kwargs: [],
    )

    result = incident_service.run_incident_detection(collections)

    assert result["incidents_detected"] == 0
    assert incident_collection.deleted is True
    assert incident_collection.inserted == []
