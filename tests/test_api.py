import asyncio

import pytest
from fastapi import HTTPException
from pydantic import ValidationError

import main
import processor
from models import IngestRequest
from storage import db


def test_ingestion_lifecycle_and_priority(monkeypatch):
    async def exercise():
        db.clear()
        processor.queue = asyncio.PriorityQueue()
        processor._worker_task = None
        processor._sequence = iter(range(1000))
        processor.PROCESSING_DELAY_SECONDS = 0
        processor.ITEM_DELAY_SECONDS = 0

        started = []
        update_batch_status = processor.update_batch_status

        def track_batch_status(ingestion_id, batch_id, ids, status):
            if status == "triggered":
                started.append(ingestion_id)
            update_batch_status(ingestion_id, batch_id, ids, status)

        monkeypatch.setattr(processor, "update_batch_status", track_batch_status)
        try:
            assert await main.health() == {"status": "ok"}

            medium = await main.ingest(
                IngestRequest(ids=[1, 2, 3, 4], priority="MEDIUM")
            )
            high = await main.ingest(
                IngestRequest(ids=[5, 6], priority="HIGH")
            )

            before_processing = await main.get_ingestion_status(medium["ingestion_id"])
            assert before_processing["status"] == "yet_to_start"
            assert len(before_processing["batches"]) == 2

            await processor.queue.join()

            assert started[0] == high["ingestion_id"]
            assert (await main.get_ingestion_status(medium["ingestion_id"]))[
                "status"
            ] == "completed"
            assert (await main.get_ingestion_status(high["ingestion_id"]))[
                "status"
            ] == "completed"

            with pytest.raises(HTTPException) as error:
                await main.get_ingestion_status("missing")
            assert error.value.status_code == 404
        finally:
            await processor.stop_worker()

    asyncio.run(exercise())


def test_ingest_requires_at_least_one_id():
    with pytest.raises(ValidationError):
        IngestRequest(ids=[], priority="HIGH")


def test_root_redirects_to_api_docs():
    response = asyncio.run(main.root())

    assert response.status_code == 307
    assert response.headers["location"] == "/docs"
