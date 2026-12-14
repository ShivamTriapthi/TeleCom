
from datetime import datetime
from pydantic import BaseModel, Field


class KPIReading(BaseModel):
    ingest_seq: int
    ts: datetime
    cell_id: str

    dl_bytes_total: int = Field(ge=0)
    prb_util: float | None = Field(default=None, ge=0, le=100)

    rrc_conn: int = Field(ge=0)
    drop_calls: int = Field(ge=0)
    call_attempts: int = Field(ge=0)

    avail_sec: int = Field(ge=0, le=300)

    traffic_bytes: int = Field(default=0, ge=0)
    traffic_gb: float = Field(default=0.0, ge=0)
