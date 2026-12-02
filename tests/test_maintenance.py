from app.maintenance import maintenance_seed, maintenance_summary, advance_schedule
def test_seed_and_summary():
    data=maintenance_seed(["P-01","P-02"],["Unassigned","Alex Morgan"])
    assert len(data["turns"])==4
    assert len(data["preventive"])==10
    s=maintenance_summary(data["turns"],data["preventive"],"2026-12-01")
    assert s["open_turns"]==4
    assert s["overdue_turns"]==3
    assert s["overdue_preventive"]==7
def test_recurrence():
    assert advance_schedule({"interval":30},"2026-12-15")["due"]=="2027-01-14"
def test_empty():
    assert maintenance_summary([],[],"2026-12-01")["open_turns"]==0
