from typing import Annotated
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, ConfigDict, Field, model_validator
from .solve import Job, choose

class Strict(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)

class Window(Strict):
    start: int = Field(ge=0, lt=1440)
    end: int = Field(gt=0, le=1440)

    @model_validator(mode="after")
    def ordered(self):
        if self.end <= self.start:
            raise ValueError("end must be greater than start")
        return self

Identifier = Annotated[str, Field(pattern=r"^[A-Za-z0-9][A-Za-z0-9_-]{0,63}$")]
class Candidate(Window):
    id: Identifier
    weight: int = Field(ge=1, le=1_000_000)

class Request(Strict):
    candidates: list[Candidate] = Field(max_length=100)
    occupied: list[Window] = Field(default_factory=list, max_length=1440)

class Chosen(Window):
    id: Identifier

class Plan(Strict):
    score: int
    jobs: list[Chosen]

app = FastAPI(title="FleetBench planner", version="1.0")
@app.post("/plan", response_model=Plan)
def plan(body: Request) -> Plan:
    if len({c.id for c in body.candidates}) != len(body.candidates):
        raise HTTPException(422, "duplicate candidate id")
    busy = sorted((s.start, s.end) for s in body.occupied)
    if any(a[1] > b[0] for a, b in zip(busy, busy[1:])):
        raise HTTPException(422, "occupied windows overlap")
    picks = choose([Job(**c.model_dump()) for c in body.candidates], busy)
    return Plan(score=sum(j.weight for j in picks),
                jobs=[Chosen(id=j.id, start=j.start, end=j.end) for j in picks])
