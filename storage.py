from typing import Dict
from models import IngestRequest, BatchStatus
from collections import defaultdict

db: Dict[str, Dict] = {}

def store(ingestion_id: str, request: IngestRequest):
    db[ingestion_id] = {"status": "yet_to_start", "batches": {}}

def update_batch_status(ingestion_id, batch_id, ids, status):
    db[ingestion_id]["batches"][batch_id] = {"ids": ids, "status": status}
    db[ingestion_id]["status"] = _calculate_status(ingestion_id)

def mark_batch_completed(ingestion_id, batch_id):
    db[ingestion_id]["batches"][batch_id]["status"] = "completed"
    db[ingestion_id]["status"] = _calculate_status(ingestion_id)

def get_status(ingestion_id):
    if ingestion_id not in db:
        return None
    batches = [
        {"batch_id": k, "ids": v["ids"], "status": v["status"]}
        for k, v in db[ingestion_id]["batches"].items()
    ]
    return {"ingestion_id": ingestion_id, "status": db[ingestion_id]["status"], "batches": batches}

def _calculate_status(ingestion_id):
    statuses = [v["status"] for v in db[ingestion_id]["batches"].values()]
    if all(s == "yet_to_start" for s in statuses):
        return "yet_to_start"
    if all(s == "completed" for s in statuses):
        return "completed"
    return "triggered"
