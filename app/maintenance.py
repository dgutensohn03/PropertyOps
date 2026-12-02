"""Fictional unit turns and preventive service schedules."""
from datetime import date, timedelta
CHECKLIST = ("Move-out inspection", "Repairs", "Paint", "Cleaning", "Final inspection")
SERVICES = (("HVAC filter replacement",90),("Smoke alarm inspection",180),("Water heater inspection",365),("Common area lighting inspection",30),("Dryer vent inspection",180))
def maintenance_seed(properties, technicians, as_of="2026-12-01"):
    day=date.fromisoformat(as_of[:10])
    names=[t for t in technicians if t!="Unassigned"] or ["Unassigned"]
    turns=[]; preventive=[]
    for i,p in enumerate(sorted(properties)):
        for j in range(2):
            n=i*2+j
            completed=n%6
            turns.append(dict(id=f"TURN-{n+1:03}", property_id=p, unit=f"{j+1}9{i%9+1}", due=(day+timedelta(days=(n%12)-3)).isoformat(), technician=names[n%len(names)], checklist=[dict(name=name,done=k<completed) for k,name in enumerate(CHECKLIST)], notes="Synthetic vacant-unit turnover"))
        for j,(name,interval) in enumerate(SERVICES):
            n=i*len(SERVICES)+j
            preventive.append(dict(id=f"PM-{n+1:03}",property_id=p, task=name, interval=interval,due=(day+timedelta(days=n%25-7)).isoformat(), technician=names[n%len(names)],last_completed=None, notes="Synthetic recurring maintenance"))
    return {"turns":turns,"preventive":preventive}
def maintenance_summary(turns, preventive, as_of):
    day=as_of[:10]
    unfinished=[r for r in turns if not all(t["done"] for t in r["checklist"])]
    return {"open_turns":len(unfinished),"overdue_turns":sum(r["due"]<day for r in unfinished),"ready_turns":len(turns)-len(unfinished),"overdue_preventive":sum(r["due"]<day for r in preventive),"due_today":sum(r["due"]==day for r in preventive)}
def advance_schedule(record, completed_on):
    """Schedule from actual completion, rather than silently skipping missed work."""
    return {**record,"last_completed":completed_on,"due":(date.fromisoformat(completed_on)+timedelta(days=record["interval"])).isoformat()}
