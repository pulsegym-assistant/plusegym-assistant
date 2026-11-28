from typing import Literal
from pydantic import BaseModel, Field


class HealthResponse(BaseModel):
    status: Literal["ok"] = "ok"


class AskRequest(BaseModel):
    question: str = Field(..., min_length=1, description="Member question in Arabic or English")


class AskResponse(BaseModel):
    status: Literal["answered", "unknown", "refused"]
    answer: str
    rule_ids: list[str] = Field(default_factory=list)
