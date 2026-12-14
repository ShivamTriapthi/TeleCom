from datetime import datetime, timezone

from app.api.v1.endpoints import network


class FakeCollection:
    def __init__(self, documents=None, count=0):
        self.documents = documents or []
        self.count = count

    def find(self, query):
        return self.documents

    def count_documents(self, query):
        return self.count


def test_network_health_endpoint(monkeypatch):
    collections = {
        "cells": FakeCollection(count=480),
        "kpi_readings": FakeCollection(count=273353),
        "incidents": FakeCollection(count=5),
    }

    monkeypatch.setattr(
        network,
        "get_collections",
        lambda: collections,
    )

    response = network.get_network_health()

    assert response.handover_ref == "NOC-7676"
    assert response.status == "success"
    assert response.data["total_cells"] == 480


def test_traffic_timeseries_endpoint(monkeypatch):
    ts = datetime(2026, 12, 7, 10, 0, tzinfo=timezone.utc)

    collections = {
        "kpi_readings": FakeCollection(documents=[
            {"ts": ts, "traffic_bytes": 1_000_000_000},
            {"ts": ts, "traffic_bytes": 2_000_000_000},
        ]),
    }

    monkeypatch.setattr(
        network,
        "get_collections",
        lambda: collections,
    )

    response = network.get_traffic_timeseries()

    assert response.handover_ref == "NOC-7676"
    assert response.data["count"] == 1
    assert response.data["series"][0]["traffic_gb"] == 3.0