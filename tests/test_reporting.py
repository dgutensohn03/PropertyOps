from app.reporting import executive_report

def test_cohort():
    rows=[dict(id="a",property_id="P1",month="2026-11",status="closed",priority="normal",cost=10,resolution_hours=3),dict(id="b",property_id="P2",month="2026-12",status="open",priority="urgent",cost=25,technician="Unassigned",pte="denied",resolution_hours=None)]
    result=executive_report(rows,"P2","2026-12")
    assert result["metrics"]["total"]==1
    assert result["recorded_cost"]==25
    assert result["metrics"]["urgent_unassigned"]==1
    assert executive_report(rows,"P3")["health"]["score"] is None
