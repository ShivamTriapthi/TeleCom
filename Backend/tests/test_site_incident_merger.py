from datetime import datetime, timedelta, timezone

from app.detection.site_incident_merger import merge_site_incidents


def test_overlapping_site_incidents_are_merged():
    start = datetime(2026, 12, 7, 10, 0, tzinfo=timezone.utc)

    incidents = [
        {
            "site_id": "SITE01",
            "cell_id": "CELL01",
            "start_ts": start,
            "end_ts": start + timedelta(minutes=15),
        },
        {
            "site_id": "SITE01",
            "cell_id": "CELL02",
            "start_ts": start + timedelta(minutes=10),
            "end_ts": start + timedelta(minutes=25),
        },
    ]

    result = merge_site_incidents(incidents)

    assert len(result) == 1
    assert result[0]["site_id"] == "SITE01"
    assert result[0]["end_ts"] == start + timedelta(minutes=25)
    assert result[0]["cell_ids"] == ["CELL01", "CELL02"]


def test_different_sites_are_not_merged():
    start = datetime(2026, 12, 7, 10, 0, tzinfo=timezone.utc)

    incidents = [
        {
            "site_id": "SITE01",
            "cell_id": "CELL01",
            "start_ts": start,
            "end_ts": start + timedelta(minutes=15),
        },
        {
            "site_id": "SITE02",
            "cell_id": "CELL02",
            "start_ts": start,
            "end_ts": start + timedelta(minutes=15),
        },
    ]

    assert len(merge_site_incidents(incidents)) == 2