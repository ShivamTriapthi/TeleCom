
from datetime import datetime


def validate_row(row: dict) -> dict:
    """
    Validate and convert one KPI CSV row.
    """

    required_fields = [
        "ingest_seq",
        "ts",
        "cell_id",
        "dl_bytes_total",
        "prb_util",
        "rrc_conn",
        "drop_calls",
        "call_attempts",
        "avail_sec",
    ]

    for field in required_fields:
        if field not in row:
            raise ValueError(f"Missing field: {field}")

    try:
        cleaned_row = {
            "ingest_seq": int(row["ingest_seq"]),
            "ts": datetime.fromisoformat(
                row["ts"].replace("Z", "+00:00")
            ),
            "cell_id": row["cell_id"].strip(),
            "dl_bytes_total": int(row["dl_bytes_total"]),
            "prb_util": (
                float(row["prb_util"])
                if row["prb_util"].strip()
                else None
            ),
            "rrc_conn": int(row["rrc_conn"]),
            "drop_calls": int(row["drop_calls"]),
            "call_attempts": int(row["call_attempts"]),
            "avail_sec": int(row["avail_sec"]),
        }

    except (ValueError, TypeError) as error:
        raise ValueError(f"Invalid KPI row: {error}") from error

    if not cleaned_row["cell_id"]:
        raise ValueError("cell_id cannot be empty")

    if cleaned_row["dl_bytes_total"] < 0:
        raise ValueError("dl_bytes_total cannot be negative")

    if cleaned_row["prb_util"] is not None:
        if not 0 <= cleaned_row["prb_util"] <= 100:
            raise ValueError("prb_util must be between 0 and 100")

    if cleaned_row["avail_sec"] < 0 or cleaned_row["avail_sec"] > 300:
        raise ValueError("avail_sec must be between 0 and 300")

    return cleaned_row
