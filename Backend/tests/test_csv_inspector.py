import csv

import pytest

from app.utils.csv_inspector import inspect_csv


def test_csv_inspector_reads_headers_and_samples(tmp_path):
    path = tmp_path / "sample.csv"

    with path.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(
            file,
            fieldnames=["cell_id", "site_id"],
        )
        writer.writeheader()
        writer.writerow({"cell_id": "CELL01", "site_id": "SITE01"})
        writer.writerow({"cell_id": "CELL02", "site_id": "SITE02"})

    result = inspect_csv(path, sample_size=1)

    assert result["file_name"] == "sample.csv"
    assert result["headers"] == ["cell_id", "site_id"]
    assert result["sample_count"] == 1
    assert result["sample_rows"][0]["cell_id"] == "CELL01"


def test_missing_csv_raises_error(tmp_path):
    with pytest.raises(FileNotFoundError):
        inspect_csv(tmp_path / "missing.csv")