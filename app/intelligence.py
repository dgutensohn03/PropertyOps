"""Explainable maintenance decision support; thresholds are demo policy, not industry benchmarks."""
from collections import Counter

POLICY = {"resolution_target": 90, "max_active_per_technician": 15, "access_target": 85, "urgent_assignment_target": 100}

def evaluate(records):
    """Return auditable counts and a score with explicit denominators."""
    active = [r for r in records if r["status"] == "open"]
    urgent = [r for r in active if r["priority"] == "urgent"]
    unassigned = [r for r in active if not r.get("technician") or r["technician"] == "Unassigned"]
    urgent_unassigned = [r for r in unassigned if r["priority"] == "urgent"]
    access = [r for r in active if r.get("pte") != "granted" or r.get("appointment_required")]
    workload = Counter(r["technician"] for r in active if r.get("technician") not in (None, "Unassigned"))
    busiest = max(workload.values(), default=0)
    return {
        "total": len(records), "active": len(active), "urgent": len(urgent),
        "unassigned": len(unassigned), "urgent_unassigned": len(urgent_unassigned),
        "access_coordination": len(access), "busiest_workload": busiest,
        "resolution_rate": 100 * (len(records)-len(active))/len(records) if records else None,
        "policy": POLICY.copy(),
    }
