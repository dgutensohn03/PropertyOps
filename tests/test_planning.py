from app.planning import forecast, scenario, benchmark, shift_month
def test_month_shift():
    assert shift_month("2026-12",1)=="2027-01"
def test_forecast_excludes_partial_boundaries():
    rows=[{"month":m} for m,n in [("2026-06",3),("2026-07",10),("2026-08",20),("2026-09",30),("2026-10",40),("2026-11",50),("2026-12",1)] for _ in range(n)]
    out=forecast(rows)
    assert out["baseline"]==40
    assert out["backtest_count"]==2
    assert out["mae"]==20
    assert out["projection"][1]["month"]=="2027-01"
def test_empty():
    assert forecast([])["baseline"] is None
def test_scenario():
    assert scenario(100,3,25,50,20)=={"capacity":75,"remaining_backlog":45,"estimated_cost":5000}
def test_benchmark():
    rows=[dict(property_id="P-01",status="closed",cost=50,resolution_hours=10),dict(property_id="P-01",status="open",cost=0,resolution_hours=None)]
    result=benchmark(rows)[0]
    assert result["resolution_rate"]==50
    assert result["cost_per_request"]==25
