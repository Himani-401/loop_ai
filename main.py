from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException
from fastapi.responses import RedirectResponse
from models import IngestRequest, IngestResponse, StatusResponse
from storage import store, get_status
from processor import add_job, start_worker, stop_worker
import uuid


@asynccontextmanager
async def lifespan(app: FastAPI):
    await start_worker()
    try:
        yield
    finally:
        await stop_worker()


app = FastAPI(
    title="Loop AI Ingestion API",
    description="Submit IDs for prioritized, batched background processing.",
    version="1.0.0",
    lifespan=lifespan,
)


@app.get("/", include_in_schema=False)
async def root():
    return RedirectResponse(url="/docs")


@app.get("/health")
async def health():
    return {"status": "ok"}


@app.post("/ingest", response_model=IngestResponse)
async def ingest(request: IngestRequest):
    ingestion_id = str(uuid.uuid4())
    store(ingestion_id, request)
    await add_job(ingestion_id, request)
    return {"ingestion_id": ingestion_id}


@app.get("/status/{ingestion_id}", response_model=StatusResponse)
async def get_ingestion_status(ingestion_id: str):
    result = get_status(ingestion_id)
    if not result:
        raise HTTPException(status_code=404, detail="Ingestion ID not found")
    return result
