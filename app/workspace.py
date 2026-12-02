"""Transparent operational scoring and date-scoped briefing for fictional data."""
from app.intelligence import evaluate
from datetime import datetime

WEIGHTS = {"resolution": 40, "assignment": 25, "access": 20, "capacity": 15}

def health(records):
    m = evaluate(records)
    active = m["active"]
    urgent = m["urgent"]
    busiest = m["busiest_workload"]
    components = {
        "resolution": m["resolution_rate"],
        "assignment": 100 * (urgent-m["urgent_unassigned"])/urgent if urgent else None,
        "access": 100 * (active-m["access_coordination"])/active if active else None,
        "capacity": min(100, 1500/busiest) if busiest else None,
    }
    weight = sum(WEIGHTS[k] for k,v in components.items() if v is not None)
    return {"score": sum(WEIGHTS[k]*v for k,v in components.items() if v is not None)/weight if weight else None,
            "components": components, "weights": WEIGHTS.copy(), "included_weight": weight}

def briefing(records, as_of):
    day = datetime.fromisoformat(as_of.replace("Z","+00:00")).date().isoformat()
    active = [r for r in records if r["status"] == "open"]
    return {"date": day, "urgent": [r["id"] for r in active if r["priority"]=="urgent"],
            "unassigned": [r["id"] for r in active if not r.get("technician") or r["technician"]=="Unassigned"],
            "appointments": [r["id"] for r in active if (r.get("scheduled_at") or "")[:10]==day],
            "access": [r["id"] for r in active if r.get("pte")!="granted" or r.get("appointment_required")]}
