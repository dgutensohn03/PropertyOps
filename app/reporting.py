"""Executive cohort reporting for fictional maintenance operations."""
from app.workspace import health
from app.planning import benchmark
from app.intelligence import evaluate

def executive_report(records, property_id=None, month=None):
    cohort=[r for r in records if (not property_id or r["property_id"]==property_id) and (not month or r["month"]==month)]
    return {"property_id":property_id,"month":month,"metrics":evaluate(cohort),
            "recorded_cost":round(sum(r["cost"] for r in cohort),2),
            "health":health(cohort),"properties":benchmark(cohort)}
