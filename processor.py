import asyncio
import itertools
import os
import uuid
from models import IngestRequest
from storage import update_batch_status, mark_batch_completed

priority_order = {"HIGH": 1, "MEDIUM": 2, "LOW": 3}
queue = asyncio.PriorityQueue()
_sequence = itertools.count()
_worker_task = None
PROCESSING_DELAY_SECONDS = float(os.getenv("BATCH_PROCESSING_DELAY_SECONDS", "5"))
ITEM_DELAY_SECONDS = float(os.getenv("ITEM_PROCESSING_DELAY_SECONDS", "1"))

async def add_job(ingestion_id: str, request: IngestRequest):
    await start_worker()
    ids = request.ids
    for i in range(0, len(ids), 3):
        batch = ids[i:i + 3]
        batch_id = str(uuid.uuid4())
        queue.put_nowait((
            priority_order[request.priority],
            next(_sequence),
            ingestion_id,
            batch_id,
            batch,
        ))
        update_batch_status(ingestion_id, batch_id, batch, "yet_to_start")


async def start_worker():
    global _worker_task
    if _worker_task is None or _worker_task.done():
        _worker_task = asyncio.create_task(worker())


async def stop_worker():
    global _worker_task
    if _worker_task is not None:
        _worker_task.cancel()
        try:
            await _worker_task
        except asyncio.CancelledError:
            pass
        _worker_task = None


async def worker():
    while True:
        _, _, ingestion_id, batch_id, batch = await queue.get()
        update_batch_status(ingestion_id, batch_id, batch, "triggered")

        await asyncio.sleep(PROCESSING_DELAY_SECONDS)
        for _ in batch:
            await asyncio.sleep(ITEM_DELAY_SECONDS)
        mark_batch_completed(ingestion_id, batch_id)
        queue.task_done()
