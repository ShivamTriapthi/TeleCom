
from pydantic import BaseModel, Field
from typing import Any


class APIResponse(BaseModel):
    handover_ref: str = "NOC-7676"
    status: str
    message: str
    data: dict[str, Any] = Field(default_factory=dict)
