from app.copilot import evidence, interpret

def test_rank_and_scope(monkeypatch):
    rows = [
        dict(property_id="P-02", status="open", priority="urgent", cost=0),
        dict(property_id="P-01", status="closed", priority="urgent", cost=12.34),
        dict(property_id="P-02", status="open", priority="normal", cost=0),
    ]
    assert evidence(rows, "urgent")["total"] == 1
    assert evidence(rows, "urgent")["properties"][0]["property_id"] == "P-02"
    assert evidence(rows, "cost")["total"] == 1234
    assert evidence(rows, "backlog")["total"] == 2
    monkeypatch.delenv("PROPERTYOPS_OLLAMA_MODEL", raising=False)
    assert interpret(evidence(rows, "urgent"))["mode"] == "analytics"

def test_empty():
    assert evidence([], "backlog")["properties"] == []
