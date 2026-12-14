
class ProcessingSummary:
    def __init__(self):
        self.processed_readings = 0
        self.total_traffic_bytes = 0
        self.prb_sum = 0.0
        self.prb_count = 0

    def add(self, row: dict) -> None:
        self.processed_readings += 1

        self.total_traffic_bytes += int(
            row.get("traffic_bytes", 0)
        )

        prb = row.get("prb_util")

        if prb is not None:
            self.prb_sum += float(prb)
            self.prb_count += 1

    @property
    def total_traffic_gb(self) -> float:
        return self.total_traffic_bytes / 1_000_000_000

    @property
    def average_prb(self):
        if self.prb_count == 0:
            return None

        return self.prb_sum / self.prb_count

    def as_dict(self) -> dict:
        return {
            "processed_readings": self.processed_readings,
            "total_traffic_bytes": self.total_traffic_bytes,
            "total_traffic_gb": self.total_traffic_gb,
            "average_prb": self.average_prb,
            "prb_readings_count": self.prb_count,
        }

