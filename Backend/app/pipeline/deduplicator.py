
def deduplicate_rows(rows: list[dict]) -> list[dict]:
    """
    Keep only the reading with the highest ingest_seq
    for each cell_id and timestamp.
    """

    unique_readings = {}

    for row in rows:
        key = (row["cell_id"], row["ts"])

        existing = unique_readings.get(key)

        if existing is None:
            unique_readings[key] = row

        elif row["ingest_seq"] > existing["ingest_seq"]:
            unique_readings[key] = row

    return list(unique_readings.values())
