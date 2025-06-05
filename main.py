from fastapi import FastAPI, HTTPException
from models import IngestRequest, IngestResponse, StatusResponse
from storage import store, get_status
from processor import add_job
import uuid

app = FastAPI()


@app.post("/ingest", response_model=IngestResponse)
async def ingest(request: IngestRequest):
    ingestion_id = str(uuid.uuid4())
    store(ingestion_id, request)
    await add_job(ingestion_id, request)
    return {"ingestion_id": ingestion_id}


@app.get("/status/{ingestion_id}", response_model=StatusResponse)
def get_ingestion_status(ingestion_id: str):
    result = get_status(ingestion_id)
    if not result:
        raise HTTPException(status_code=404, detail="Ingestion ID not found")
    return result
