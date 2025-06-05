# 🔄 Priority-based Data Ingestion API

This project implements an asynchronous, rate-limited data ingestion system with priority-based processing using FastAPI.

---

## 🚀 Features
- ✅ Submit ingestion requests with `HIGH`, `MEDIUM`, `LOW` priority.
- ✅ Async job queue with batch processing (3 IDs per batch).
- ✅ Rate limiting: 1 batch every 5 seconds.
- ✅ `/status/<ingestion_id>` API with detailed batch tracking.

---

## 🛠 Tech Stack
- FastAPI + Uvicorn


---

## 📦 Setup Locally

```bash
git clone https://github.com/yourusername/data-ingestion-api.git
cd data-ingestion-api
pip install -r requirements.txt
uvicorn main:app --reload



---

### 4. ✅ `test_app.py` – Example Test File

```python
import time
import pytest
from fastapi.testclient import TestClient
from main import app

client = TestClient(app)

def test_priority_and_rate_limit():
    # Submit LOW priority
    res1 = client.post("/ingest", json={"ids": list(range(1, 7)), "priority": "LOW"})
    id1 = res1.json()["ingestion_id"]

    # Wait 1 sec, then submit HIGH priority
    time.sleep(1)
    res2 = client.post("/ingest", json={"ids": [101, 102, 103], "priority": "HIGH"})
    id2 = res2.json()["ingestion_id"]

    assert res1.status_code == 200
    assert res2.status_code == 200

    time.sleep(10)

    status_high = client.get(f"/status/{id2}").json()
    assert status_high["batches"][0]["ids"] == [101, 102, 103]
    assert status_high["batches"][0]["status"] in ["triggered", "completed"]

    status_low = client.get(f"/status/{id1}").json()
    assert status_low["batches"][0]["status"] in ["triggered", "completed"]


![image](https://github.com/user-attachments/assets/5b8f60ee-d1ea-4c3f-8ee8-6c76b284226b)
