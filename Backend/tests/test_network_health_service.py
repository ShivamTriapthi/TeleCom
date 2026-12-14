from app.services.network_health_service import (
    build_network_health_summary,
)


class FakeCollection:
    def __init__(self, count):
        self.count = count
        self.queries = []

    def count_documents(self, query):
        self.queries.append(query)
        return self.count


def test_network_health_summary():
    cells = FakeCollection(480)
    readings = FakeCollection(273353)
    incidents = FakeCollection(12)

    result = build_network_health_summary(
        cells,
        readings,
        incidents,
    )

    assert result["total_cells"] == 480
    assert result["total_readings"] == 273353
    assert result["planned_incidents"] == 12
    assert result["unplanned_incidents"] == 12

    assert incidents.queries == [
        {"classification": "unplanned"},
        {"classification": "planned"},
    ]