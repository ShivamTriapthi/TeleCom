from datetime import datetime, timezone
from pydantic import BaseModel, Field


class CellReference(BaseModel):
    cell_id: str
    site_id: str
    cluster: str
    vendor: str
    band_mhz: int
    status: str
    decommissioned_at: datetime | None = None


class MaintenanceWindow(BaseModel):
    ticket: str
    site_id: str
    activity: str
    start_ts: datetime
    end_ts: datetime

    def contains(self, start: datetime, end: datetime) -> bool:
        return self.start_ts <= start and end <= self.end_ts