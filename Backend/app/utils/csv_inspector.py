import csv
from pathlib import Path


def inspect_csv(file_path, sample_size=5):
    path = Path(file_path)

    if not path.exists():
        raise FileNotFoundError(f"CSV file not found: {path}")

    if sample_size < 0:
        raise ValueError("sample_size cannot be negative")

    with path.open(
        "r",
        encoding="utf-8-sig",
        newline="",
    ) as file:
        reader = csv.DictReader(file)

        if not reader.fieldnames:
            raise ValueError("CSV headers are missing")

        headers = reader.fieldnames
        samples = []

        for index, row in enumerate(reader):
            if index >= sample_size:
                break

            samples.append(row)

    return {
        "file_name": path.name,
        "headers": headers,
        "sample_rows": samples,
        "sample_count": len(samples),
    }