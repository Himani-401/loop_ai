import requests
import time

BASE_URL = "http://localhost:8000"

def test_priority_and_rate_limit():
    res1 = requests.post(f"{BASE_URL}/ingest", json={"ids": [1, 2, 3, 4, 5], "priority": "MEDIUM"})
    id1 = res1.json()["ingestion_id"]

    time.sleep(1)

    res2 = requests.post(f"{BASE_URL}/ingest", json={"ids": [6, 7, 8, 9], "priority": "HIGH"})
    id2 = res2.json()["ingestion_id"]

    time.sleep(6)

    res_status1 = requests.get(f"{BASE_URL}/status/{id1}").json()
    res_status2 = requests.get(f"{BASE_URL}/status/{id2}").json()

    print("Status MEDIUM:", res_status1)
    print("Status HIGH:", res_status2)

    assert any(b["ids"] == [6, 7, 8] for b in res_status2["batches"])
    assert res_status2["status"] in ["triggered", "completed"]
