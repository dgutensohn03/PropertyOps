"""Versioned SQL snapshots for prototype modules; not a multi-tenant security boundary."""
from typing import Literal, Annotated
from datetime import date, datetime, timezone
from uuid import uuid4
from pydantic import BaseModel, ConfigDict, Field, model_validator
from sqlalchemy import Table, Column, String, Integer, JSON, ForeignKey, UniqueConstraint, select, insert, update
from sqlalchemy.exc import IntegrityError
from app.db import metadata

modules = Table("module_snapshots", metadata, Column("name", String(30), primary_key=True),
                Column("revision", Integer, nullable=False), Column("payload", JSON, nullable=False))
module_audit = Table("module_audit", metadata,
    Column("id",String(36),primary_key=True),
    Column("module",String(30),ForeignKey("module_snapshots.name"),nullable=False,index=True),
    Column("revision",Integer,nullable=False),
    Column("timestamp",String(40),nullable=False),
    Column("changes",JSON,nullable=False),
    Column("actor",String(80),nullable=True),
    UniqueConstraint("module","revision",name="uq_module_audit_revision"))
Short = Annotated[str, Field(min_length=1,max_length=120)]
Money = Annotated[float, Field(ge=0,le=10000000,allow_inf_nan=False)]
Quantity = Annotated[int, Field(ge=0,le=10000000,strict=True)]
class Model(BaseModel):
    model_config=ConfigDict(extra="forbid")
class Item(Model):
    id: Short
class PropertyItem(Item):
    property_id: Short
class Check(Model):
    name: Short
    done: bool
class Turn(PropertyItem):
    unit: Short
    due: date
    technician: Short
    checklist: list[Check] = Field(min_length=1,max_length=30)
    notes: str = Field(max_length=1000)
class Service(PropertyItem):
    task: Short
    interval: int = Field(ge=1,le=3650,strict=True)
    due: date
    technician: Short
    last_completed: date|None=None
    notes: str = Field(max_length=1000)
class Maintenance(Model):
    turns: list[Turn] = Field(max_length=10000)
    preventive: list[Service] = Field(max_length=10000)
class Inventory(PropertyItem):
    name: Short
    sku: Short
    quantity: Quantity
    reorder: Quantity
    unit_cost: Money
class Asset(PropertyItem):
    name: Short
    category: Literal["HVAC","Plumbing","Electrical","Appliances","Other"]
    unit: Short
    installed: str = Field(max_length=10)
    warranty_end: str = Field(max_length=10)
    condition: Literal["Good","Fair","Poor"]
    vendor_id: str = Field(max_length=120)
    notes: str = Field(max_length=1000)
    @model_validator(mode="after")
    def dates(self):
        for value in (self.installed,self.warranty_end):
            if value: date.fromisoformat(value)
        if self.installed and self.warranty_end and self.warranty_end<self.installed:
            raise ValueError("Warranty precedes installation")
        return self
class Vendor(Item):
    name: Short
    specialty: Short
    contact: Short
    email: str = Field(pattern=r"^[^\s@]+@[^\s@]+\.invalid$",max_length=120)
    status: Literal["Active","Inactive"]
class Budget(PropertyItem):
    month: str = Field(pattern=r"^\d{4}-(0[1-9]|1[0-2])$")
    allocation: Money
class Movement(Item):
    item_id: Short
    name: Short
    delta: int = Field(ge=-100000,le=100000,strict=True)
    reason: str = Field(min_length=1,max_length=200)
    date: date
class Resources(Model):
    inventory: list[Inventory] = Field(max_length=10000)
    assets: list[Asset] = Field(max_length=10000)
    vendors: list[Vendor] = Field(max_length=10000)
    budgets: list[Budget] = Field(max_length=10000)
    transactions: list[Movement] = Field(max_length=20000)
    @model_validator(mode="after")
    def relationships(self):
        vendors={r.id for r in self.vendors}
        if any(r.vendor_id and r.vendor_id not in vendors for r in self.assets):
            raise ValueError("Unknown asset vendor")
        for keys in ([(r.property_id,r.sku.casefold()) for r in self.inventory],
                     [(r.property_id,r.month) for r in self.budgets]):
            if len(set(keys))!=len(keys): raise ValueError("Duplicate property/SKU or property/month")
        return self
class Action(Item):
    title: str = Field(min_length=1,max_length=200)
    owner: str = Field(min_length=1,max_length=80)
    due: str = Field(max_length=10)
    status: Literal["Open","In progress","Complete"]
    @model_validator(mode="after")
    def due_date(self):
        if self.due: date.fromisoformat(self.due)
        return self
class Planning(Model):
    resolution: float = Field(ge=0,le=100,allow_inf_nan=False)
    access: float = Field(ge=0,le=100,allow_inf_nan=False)
    tasks: list[Action] = Field(max_length=10000)
class Write(Model):
    revision: int = Field(ge=0,strict=True)
    payload: dict
SCHEMAS={"maintenance":Maintenance,"resources":Resources,"planning":Planning}
def validate(name,payload):
    result=SCHEMAS[name].model_validate(payload).model_dump(mode="json")
    for items in result.values():
        if isinstance(items,list):
            ids=[r["id"] for r in items]
            if len(ids)!=len(set(ids)): raise ValueError("Duplicate record ID")
    return result
def read_module(engine,name,default):
    with engine.connect() as c:
        row=c.execute(select(modules).where(modules.c.name==name)).mappings().first()
    return {"revision":row["revision"],"payload":row["payload"]} if row else {"revision":0,"payload":default}
def change_summary(before,after):
    result={}
    for key,value in after.items():
        old=before.get(key)
        if isinstance(value,list):
            a={r["id"]:r for r in old or []}
            b={r["id"]:r for r in value}
            result[key]={"added":sorted(b.keys()-a.keys()),"removed":sorted(a.keys()-b.keys()),
                         "updated":sorted(k for k in a.keys()&b.keys() if a[k]!=b[k])}
        elif old!=value:
            result[key]={"before":old,"after":value}
    return result

def audit_events(engine,name,limit=50):
    with engine.connect() as c:
        return [dict(r) for r in c.execute(select(module_audit).where(module_audit.c.module==name).order_by(module_audit.c.revision.desc()).limit(limit)).mappings()]
class Conflict(Exception): pass
def write_module(engine,name,revision,payload,actor=None):
    payload=validate(name,payload)
    try:
        with engine.begin() as c:
            previous=c.execute(select(modules.c.payload).where(modules.c.name==name,modules.c.revision==revision)).scalar_one_or_none() or {}
            if revision==0:
                c.execute(insert(modules).values(name=name,revision=1,payload=payload))
            else:
                result=c.execute(update(modules).where(modules.c.name==name,modules.c.revision==revision).values(revision=revision+1,payload=payload))
                if result.rowcount!=1: raise Conflict("Stale module revision; reload before editing")
            c.execute(insert(module_audit).values(id=str(uuid4()),module=name,revision=revision+1,timestamp=datetime.now(timezone.utc).isoformat(),changes=change_summary(previous,payload),actor=actor))
    except IntegrityError as exc:
        raise Conflict("Module already saved; reload before editing") from exc
    return {"revision":revision+1,"payload":payload}
