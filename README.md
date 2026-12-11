# Loop AI Priority-Based Ingestion API

An asynchronous FastAPI backend that accepts ID lists, splits them into batches
of three, and processes queued batches in priority order (`HIGH`, `MEDIUM`,
then `LOW`).

## Features

- Submit jobs with `HIGH`, `MEDIUM`, or `LOW` priority.
- Track per-batch and overall ingestion status.
- Health check at `/health`.
- Interactive API documentation at `/docs`.

The root URL (`/`) redirects to `/docs`.

Processing is simulated. The default delay is five seconds per batch plus one
second per ID; set `BATCH_PROCESSING_DELAY_SECONDS` and
`ITEM_PROCESSING_DELAY_SECONDS` to adjust it.

## Run locally

```powershell
python -m pip install -r requirements.txt
uvicorn main:app --reload
```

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

## Deploy to Render

The included `render.yaml` defines a free Render web service. Connect this
GitHub repository in Render and create a Blueprint from the repository; Render
will build and start the API using that configuration. After deployment, visit
`https://<your-service>.onrender.com/` to open the API docs and check
`https://<your-service>.onrender.com/health`.

## Tests

```powershell
pytest -q
```

## Demo limitations

Ingestion records and the queue are held in memory, so they are lost when the
process restarts. Run one application process only. This backend is suitable
for a demonstration, not production workloads; production use needs durable
storage and a distributed task queue.
