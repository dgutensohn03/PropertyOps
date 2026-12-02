"""Descriptive forecasting and workload scenarios; synthetic portfolio only."""
from collections import Counter
from datetime import date
from statistics import mean

def shift_month(month, offset):
    y,m=map(int,month.split("-"))
    index=y*12+m-1+offset
    return f"{index//12:04d}-{index%12+1:02d}"

def forecast(rows, as_of="2026-12-01"):
    """Trailing three-month mean, excluding boundary months with unknown coverage.
    Rolling-origin MAE uses only earlier observations. Not a seasonal model.
    """
    anchor=as_of[:7]
    counts=Counter(r["month"] for r in rows if r["month"]<anchor)
    history=[]
    if counts:
        current=shift_month(min(counts),1)
        while current<anchor:
            history.append({"month":current,"count":counts[current]})
            current=shift_month(current,1)
    values=[r["count"] for r in history]
    errors=[abs(values[i]-mean(values[i-3:i])) for i in range(3,len(values))]
    baseline=mean(values[-3:]) if len(values)>=3 else None
    return {"history":history,"baseline":baseline,"mae":mean(errors) if errors else None,
            "backtest_count":len(errors),"projection":[{"month":shift_month(anchor,i),"count":baseline} for i in range(3)] if baseline is not None else []}

def scenario(monthly_demand, tech_count, jobs_per_tech, mean_cost, backlog=0):
    if min(monthly_demand,tech_count,jobs_per_tech,mean_cost,backlog)<0:
        raise ValueError("Inputs must be nonnegative")
    capacity=tech_count*jobs_per_tech
    return {"capacity":capacity,"remaining_backlog":max(0,backlog+monthly_demand-capacity),
            "estimated_cost":monthly_demand*mean_cost}

def benchmark(rows):
    grouped={}
    for r in rows: grouped.setdefault(r["property_id"],[]).append(r)
    result=[]
    for key,items in sorted(grouped.items()):
        closed=[r for r in items if r["status"]=="closed"]
        result.append({"property_id":key,"count":len(items),"resolution_rate":100*len(closed)/len(items),
                       "cost_per_request":sum(r["cost"] for r in items)/len(items),
                       "average_hours":mean(r["resolution_hours"] for r in closed) if closed else None})
    return result
