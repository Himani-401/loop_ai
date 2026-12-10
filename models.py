from typing import List, Literal

from pydantic import BaseModel, Field

class IngestRequest(BaseModel):
    ids: List[int] = Field(min_length=1)
    priority: Literal["HIGH", "MEDIUM", "LOW"]

class IngestResponse(BaseModel):
    ingestion_id: str

class BatchStatus(BaseModel):
    batch_id: str
    ids: List[int]
    status: Literal["yet_to_start", "triggered", "completed"]

class StatusResponse(BaseModel):
    ingestion_id: str
    status: Literal["yet_to_start", "triggered", "completed"]
    batches: List[BatchStatus]
