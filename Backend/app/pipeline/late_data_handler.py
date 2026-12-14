
import json
import sqlite3
import tempfile
from pathlib import Path
from datetime import datetime, timezone


class LateDataHandler:
    """
    Disk-backed staging for late and duplicate KPI readings.

    A reading is finalized only after the input stream is complete.
    This avoids unsafe early watermark finalization.
    """

    def __init__(self, lateness_hours: int = 2):
        self.lateness_hours = lateness_hours

        temp_file = tempfile.NamedTemporaryFile(
            suffix=".sqlite3",
            delete=False
        )

        self.db_path = Path(temp_file.name)
        temp_file.close()

        self.connection = sqlite3.connect(str(self.db_path))

        self.connection.execute("""
            CREATE TABLE readings (
                cell_id TEXT NOT NULL,
                event_time REAL NOT NULL,
                ingest_seq INTEGER NOT NULL,
                payload TEXT NOT NULL,
                PRIMARY KEY (cell_id, event_time)
            )
        """)

        self.connection.commit()

    def add(self, row: dict):
        """
        Insert a reading or replace it if a higher ingest_seq arrives.
        """

        timestamp = row["ts"].timestamp()

        payload = row.copy()
        payload["ts"] = row["ts"].isoformat()

        self.connection.execute("""
            INSERT INTO readings (
                cell_id, event_time, ingest_seq, payload
            )
            VALUES (?, ?, ?, ?)

            ON CONFLICT(cell_id, event_time)
            DO UPDATE SET
                ingest_seq = excluded.ingest_seq,
                payload = excluded.payload
            WHERE excluded.ingest_seq > readings.ingest_seq
        """, (
            row["cell_id"],
            timestamp,
            row["ingest_seq"],
            json.dumps(payload)
        ))

    def commit(self):
        self.connection.commit()

    def iter_sorted(self):
        """
        Yield final unique readings in chronological order per cell.
        """

        cursor = self.connection.execute("""
            SELECT payload
            FROM readings
            ORDER BY cell_id, event_time
        """)

        for (payload,) in cursor:
            row = json.loads(payload)

            row["ts"] = datetime.fromisoformat(row["ts"])

            yield row

    def count(self):
        cursor = self.connection.execute(
            "SELECT COUNT(*) FROM readings"
        )

        return cursor.fetchone()[0]

    def close(self):
        """
        Close and remove temporary staging database.
        """

        self.connection.close()

        if self.db_path.exists():
            self.db_path.unlink()
