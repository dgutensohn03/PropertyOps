"""Deterministic fictional inventory, asset, vendor and budget records."""
from collections import defaultdict
from datetime import date

def resource_seed(properties):
    properties=sorted(properties)
    inventory=[]; assets=[]; budgets=[]
    vendors=[
        dict(id="VEN-001",name="Demo Mechanical Services",specialty="HVAC",contact="Service desk",email="mechanical@example.invalid",status="Active"),
        dict(id="VEN-002",name="Demo Plumbing Partners",specialty="Plumbing",contact="Dispatch",email="plumbing@example.invalid",status="Active"),
        dict(id="VEN-003",name="Demo Electrical Solutions",specialty="Electrical",contact="Service desk",email="electrical@example.invalid",status="Active"),
    ]
    for i,p in enumerate(properties):
        for j,(name,sku,minimum,cost) in enumerate([("HVAC filter 16×25","FLT",12,9.5),("Smoke alarm","ALM",5,24),("Faucet cartridge","CRT",6,18),("LED bulb","LED",15,4.75)]):
            inventory.append(dict(id=f"INV-{i*4+j+1:03}",property_id=p,name=name,sku=f"{sku}-{i+1:02}",quantity=(i*7+j*5)%32,reorder=minimum,unit_cost=cost))
        for j,(name,category) in enumerate([("Split-system HVAC","HVAC"),("Electric water heater","Plumbing"),("Refrigerator","Appliances")]):
            assets.append(dict(id=f"AST-{i*3+j+1:03}",property_id=p,name=name,category=category,unit=f"{j+1}01",installed=f"{2015+(i+j)%10}-06-01",warranty_end=f"{2025+(i+j)%10}-06-01",condition=["Good","Fair","Poor"][(i+j)%3],vendor_id=vendors[j]["id"] if j<2 else "",notes="Fictional equipment record"))
        for month in ("2026-10","2026-11","2026-12"):
            budgets.append(dict(id=f"BUD-{p}-{month}",property_id=p,month=month,allocation=3500+i*250))
    return dict(inventory=inventory,assets=assets,vendors=vendors,budgets=budgets,transactions=[])

def budget_summary(budgets, records):
    actual=defaultdict(float)
    for r in records:
        # Cost attribution uses creation month, not invoice or posting date.
        actual[(r["property_id"],r["month"])]+=r["cost"]
    return [{**b,"actual":round(actual[(b["property_id"],b["month"])],2),"remaining":round(b["allocation"]-actual[(b["property_id"],b["month"])],2)} for b in budgets]

def resource_summary(resources,records):
    return dict(low_stock=sum(r["quantity"]<=r["reorder"] for r in resources["inventory"]),
                inventory_value=round(sum(r["quantity"]*r["unit_cost"] for r in resources["inventory"]),2),
                poor_assets=sum(r["condition"]=="Poor" for r in resources["assets"]),
                over_budget=sum(r["remaining"]<0 for r in budget_summary(resources["budgets"],records)))
