from app.intelligence import evaluate
from app.dashboard import dashboard_payload
from app.etl import transform
from app.seed import generate

def test_counts_and_empty():
    assert evaluate([])["resolution_rate"] is None
    records=[dict(status="open", priority="urgent", technician="Unassigned", pte="denied"),dict(status="closed",priority="normal",technician="Alex Morgan",pte="granted")]
    result=evaluate(records)
    assert result["urgent_unassigned"]==1
    assert result["access_coordination"]==1
    assert result["resolution_rate"]==50

def test_reference():
    data=dashboard_payload(transform(generate()))
    assert data["intelligence"]==evaluate(data["records"])
    assert data["intelligence"]["active"]>0
