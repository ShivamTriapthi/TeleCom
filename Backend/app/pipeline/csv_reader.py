
import csv
from pathlib import Path
from typing import Iterator


def stream_csv(file_path: Path) -> Iterator[dict]:
    """
    Read a CSV file one row at a time.

    This avoids loading the complete CSV into memory.
    """

    if not file_path.exists():
        raise FileNotFoundError(
            f"CSV file not found: {file_path}"
        )

    with file_path.open(
        mode="r",
        encoding="utf-8-sig",
        newline=""
    ) as file:

        reader = csv.DictReader(file)

        if not reader.fieldnames:
            raise ValueError(
                f"CSV file is empty or has no header: {file_path}"
            )

        for row in reader:
            yield row
