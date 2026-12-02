"""6 API tests. Run from project root:  pytest"""


def test_health_is_public_and_reports_points(client):
    r = client.get("/health")
    assert r.status_code == 200
    body = r.json()
    assert body["status"] == "ok" and body["points"] > 0


def test_search_requires_valid_api_key(client):
    payload = {"query": "annual leave", "top_k": 3}
    assert client.post("/search", json=payload).status_code == 401
    assert client.post("/search", json=payload, headers={"X-API-Key": "wrong"}).status_code == 401


def test_search_returns_expected_fields_and_relevant_hit(client, headers):
    r = client.post("/search", json={"query": "how many days of annual leave", "top_k": 3},
                    headers=headers)
    assert r.status_code == 200
    body = r.json()
    assert 1 <= body["count"] <= 3
    hit = body["results"][0]
    assert set(hit) == {"source", "page", "section", "score", "text"}
    assert hit["source"] == "leave_policy.pdf"
    scores = [h["score"] for h in body["results"]]
    assert scores == sorted(scores, reverse=True)


def test_search_validation_rejects_bad_input(client, headers):
    for bad in ({"query": "x", "top_k": 0}, {"query": "x", "top_k": 21},
                {"query": "", "top_k": 5}, {"query": "x", "doc_type": "XLS"}):
        assert client.post("/search", json=bad, headers=headers).status_code == 422


def test_doc_type_and_min_score_filters(client, headers):
    r = client.post("/search", json={"query": "home office allowance", "top_k": 10,
                                     "doc_type": "DOCX"}, headers=headers)
    assert r.status_code == 200 and r.json()["count"] > 0
    assert all(h["source"].endswith(".docx") for h in r.json()["results"])
    r = client.post("/search", json={"query": "home office allowance", "top_k": 10,
                                     "min_score": 0.99}, headers=headers)
    assert r.json()["count"] == 0


def test_upload_document_then_find_it(client, headers):
    files = {"file": ("cafeteria.txt", b"1. Cafeteria\n\nThe cafeteria serves vegetarian lunch "
                                       b"every Friday at the rooftop terrace.", "text/plain")}
    r = client.post("/documents", files=files, headers=headers)
    assert r.status_code == 201 and r.json()["chunks_indexed"] >= 1
    bad = client.post("/documents", files={"file": ("x.exe", b"MZ", "application/octet-stream")},
                      headers=headers)
    assert bad.status_code == 415
    s = client.post("/search", json={"query": "vegetarian lunch rooftop", "top_k": 1}, headers=headers)
    assert s.json()["results"][0]["source"] == "cafeteria.txt"
