from typing import Literal

from pydantic import BaseModel, Field


class ProblemLog(BaseModel):
    title: str
    topic: str
    difficulty: Literal["Easy", "Medium", "Hard"]
    language: str
    status: Literal["Solved", "Need Revision", "Attempted"]
    time_minutes: int | None = Field(default=None, gt=0)
    notes: str = Field(default="")
