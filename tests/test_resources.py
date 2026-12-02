from app.resources import resource_seed, budget_summary, resource_summary

def test_seed():
    data=resource_seed(["P-02","P-01"])
    assert len(data["inventory"])==8
    assert len(data["assets"])==6
    assert len(data["budgets"])==6
    assert all(r["email"].endswith(".invalid") for r in data["vendors"])
    assert data==resource_seed(["P-01","P-02"])

def test_cost_attribution_and_alerts():
    data=resource_seed(["P-01"])
    rows=[dict(property_id="P-01",month="2026-10",cost=4000),dict(property_id="P-01",month="2026-09",cost=200)]
    b=budget_summary(data["budgets"],rows)[0]
    assert b["actual"]==4000
    assert b["remaining"]==-500
    assert resource_summary(data,rows)["over_budget"]==1
    assert resource_summary(data,rows)["low_stock"]>0
