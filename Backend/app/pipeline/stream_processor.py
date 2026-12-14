
from pathlib import Path

from app.pipeline.csv_reader import stream_csv
from app.pipeline.data_validator import validate_row
from app.pipeline.late_data_handler import LateDataHandler


def stage_kpi_file(
    file_path: Path,
    lateness_hours: int = 2
) -> LateDataHandler:
    """
    Read KPI CSV row by row, validate and stage readings.

    Returns a disk-backed handler containing deduplicated data.
    Caller must close the handler after processing.
    """

    handler = LateDataHandler(lateness_hours)

    total_rows = 0

    try:
        for raw_row in stream_csv(file_path):

            clean_row = validate_row(raw_row)

            handler.add(clean_row)

            total_rows += 1

            if total_rows % 10000 == 0:
                handler.commit()
                print(f"Rows staged: {total_rows}")

        handler.commit()

        print(f"Total input rows: {total_rows}")
        print(f"Clean unique readings: {handler.count()}")

        return handler

    except Exception:
        handler.close()
        raise
