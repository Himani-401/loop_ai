# Loop AI Ingestion API

A small FastAPI backend for accepting ID lists, splitting them into batches of
three, and processing queued batches in priority order (`HIGH`, `MEDIUM`, then
`LOW`).

## Run locally

```powershell
python -m pip install -r requirements.txt
uvicorn main:app --reload
```

Open [http://localhost:8000/docs](http://localhost:8000/docs) for the
interactive API documentation. The health endpoint is
[http://localhost:8000/health](http://localhost:8000/health).

## Try it

Submit an ingestion:

```powershell
Invoke-RestMethod -Method Post `
  -Uri http://localhost:8000/ingest `
  -ContentType "application/json" `
  -Body '{"ids":[1,2,3,4],"priority":"HIGH"}'
```

Use the returned `ingestion_id` to poll its status:

```powershell
Invoke-RestMethod http://localhost:8000/status/<ingestion_id>
```

Requests require at least one ID and a priority of `HIGH`, `MEDIUM`, or `LOW`.
Processing is simulated; the delay can be adjusted with
`BATCH_PROCESSING_DELAY_SECONDS` and `ITEM_PROCESSING_DELAY_SECONDS`.

## Tests

```powershell
pytest -q
```

## Demo limitations

Ingestion records and the priority queue are held in memory. They are lost when
the process restarts, and this demo should run as a single application process.
Use durable storage and a distributed task queue before deploying for
production workloads.
