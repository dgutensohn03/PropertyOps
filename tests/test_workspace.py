from app.workspace import health, briefing
from app.dashboard import dashboard_payload
from app.seed import generate
from app.etl import transform

def test_empty():
    assert health([])["score"] is None

def test_health():
    rows=[dict(id="a",status="open",priority="urgent",technician="Unassigned",pte="denied"),dict(id="b",status="closed",priority="normal")]
    result=health(rows)
    assert result["included_weight"]==85
    assert abs(result["score"]-2000/85)<1e-9

def test_briefing():
    rows=[dict(id="a",status="open",priority="urgent",technician="Unassigned",pte="denied",scheduled_at="2026-12-01T20:00")]
    assert briefing(rows,"2026-12-01T18:00:00Z")["appointments"]==["a"]

def test_snapshot():
    data=dashboard_payload(transform(generate()))
    assert data["health"]==health(data["records"])
    assert data["briefing"]["date"]=="2026-12-01"
