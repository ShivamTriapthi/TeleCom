
from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field


class Incident(BaseModel):
    cell_id: str
    site_id: str | None = None

    start_ts: datetime
    end_ts: datetime

    down_intervals: int = Field(ge=2)
    duration_minutes: int = Field(ge=10)

    classification: Literal[
        "planned",
        "unplanned"
    ]

    @property
    def is_planned(self) -> bool:
        return self.classification == "planned"
