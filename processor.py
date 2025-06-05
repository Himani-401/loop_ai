import asyncio
import uuid
import time
from collections import deque
from models import IngestRequest
from storage import update_batch_status, mark_batch_completed

priority_order = {"HIGH": 1, "MEDIUM": 2, "LOW": 3}
queue = deque()
rate_limit = asyncio.Semaphore(1)

async def add_job(ingestion_id: str, request: IngestRequest):
    ids = request.ids
    for i in range(0, len(ids), 3):
        batch = ids[i:i + 3]
        batch_id = str(uuid.uuid4())
        queue.append((priority_order[request.priority], time.time(), ingestion_id, batch_id, batch))
        update_batch_status(ingestion_id, batch_id, batch, "yet_to_start")

    asyncio.create_task(worker())

async def worker():
    while queue:
        sorted_q = sorted(queue, key=lambda x: (x[0], x[1]))
        item = sorted_q.pop(0)
        queue.remove(item)
        priority, _, ingestion_id, batch_id, batch = item
        update_batch_status(ingestion_id, batch_id, batch, "triggered")

        async with rate_limit:
            await asyncio.sleep(5) 
            for id in batch:
                await asyncio.sleep(1) 
            mark_batch_completed(ingestion_id, batch_id)
