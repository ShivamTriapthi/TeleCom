from app.services.analysis_service import calculate_analysis


def test_analysis_calculations():
    readings = [
        {"traffic_bytes": 1000, "prb_util": 20},
        {"traffic_bytes": 2000, "prb_util": 40},
        {"traffic_bytes": 3000, "prb_util": None},
    ]

    incidents = [
        {"classification": "planned"},
        {"classification": "unplanned"},
        {"classification": "unplanned"},
    ]

    sleeping_cells = [
        {"cell_id": "MH1001-1"},
        {"cell_id": "MH1002-1"},
    ]

    result = calculate_analysis(
        readings,
        incidents,
        sleeping_cells,
    )

    assert result["A1_clean_readings"] == 3
    assert result["A2_total_traffic_bytes"] == 6000
    assert result["A3_unplanned_incidents"] == 2
    assert result["A4_mean_prb"] == 30
    assert result["A4_prb_sample_count"] == 2
    assert result["A5_sleeping_cell_ids"] == [
        "MH1001-1",
        "MH1002-1",
    ]


def test_analysis_handles_empty_data():
    result = calculate_analysis([], [], [])

    assert result["A1_clean_readings"] == 0
    assert result["A2_total_traffic_bytes"] == 0
    assert result["A3_unplanned_incidents"] == 0
    assert result["A4_mean_prb"] == 0
    assert result["A5_sleeping_cell_ids"] == []