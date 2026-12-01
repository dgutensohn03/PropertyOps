"""Synthetic directory, validated maintenance updates and transactional history."""
from datetime import datetime, timezone, timedelta
from typing import Literal
from uuid import uuid4
from pydantic import BaseModel, Field, model_validator
from sqlalchemy import Table, Column, String, Text, select, insert, update, delete
from app.db import metadata, orders, read_orders
from app.models import WorkOrder
import json

details = Table('work_order_details', metadata, Column('order_id', String(80), primary_key=True), Column('payload', Text, nullable=False))
history = Table('maintenance_history', metadata, Column('id', String(80), primary_key=True), Column('order_id', String(80), nullable=False), Column('timestamp', String(40), nullable=False), Column('action', String(30), nullable=False), Column('payload', Text, nullable=False))

TECHNICIANS = ['Unassigned', 'Alex Morgan', 'Jamie Rivera', 'Taylor Brooks', 'Jordan Lee', 'Casey Bennett', 'Sam Patel', 'Morgan Ellis', 'Riley Chen']
profiles = Table('technician_profiles', metadata, Column('name', String(80), primary_key=True), Column('payload', Text, nullable=False))
def initial_profiles():
    return [dict(name=name, role=['Maintenance supervisor','Maintenance technician','HVAC specialist','Maintenance technician'][i%4], specialty=['General','Plumbing','HVAC','Electrical'][i%4], email=name.lower().replace(' ','.')+'@example.invalid', availability=['Available','On shift','On shift','Off shift'][i%4]) for i,name in enumerate(TECHNICIANS[1:])]

def technician_profiles(engine=None):
    result = {p['name']:p for p in initial_profiles()}
    if engine is not None:
        with engine.connect() as c:
            for row in c.execute(select(profiles)).mappings():
                data=json.loads(row['payload'])
                if data.get('deleted'): result.pop(row['name'],None)
                else: result[row['name']]=data
    return list(result.values())

class TechnicianEdit(BaseModel):
    name: str = Field(min_length=2,max_length=80,pattern=r'^[A-Za-z][A-Za-z .\-]{1,79}
def directory(properties):
    residents = []
    for p in sorted(set(properties)):
        for i in range(1, 17):
            rid = f'{p}-R{i:02}'
            residents.append(dict(id=rid, property_id=p, unit=f'{(i-1)//4+1}{(i-1)%4+1:02}', name=f'{["Avery","Cameron","Jordan","Morgan","Taylor","Casey","Rowan","Skyler"][i%8]} {["Reed","Parker","Hayes","Rivera","Brooks","Chen","Ellis","Bennett"][(i+int(p[2:]))%8]} (Demo)', email=f'{rid.lower()}@example.invalid', contact='Email', pets=i%5==0))
    return residents

class MaintenanceEdit(BaseModel):
    property_id: str
    resident_id: str
    category: Literal['HVAC','Plumbing','Electrical','Appliances','Other']
    priority: Literal['normal','urgent']
    stage: Literal['open','assigned','in_progress','on_hold','closed']
    technician: str
    pte: Literal['unknown','granted','denied']
    appointment_required: bool = False
    scheduled_at: str = Field(default='', max_length=32)
    access_notes: str = Field(default='', max_length=500)
    description: str = Field(min_length=1, max_length=1000)
    notes: str = Field(default='', max_length=2000)
    cost: float = Field(ge=0, allow_inf_nan=False)
    @model_validator(mode='after')
    def validate_access(self):
        if self.stage in ('assigned','in_progress') and self.technician == 'Unassigned':
            raise ValueError('Assign a technician first')
        if self.scheduled_at:
            datetime.fromisoformat(self.scheduled_at)
        if self.stage == 'in_progress' and (self.pte != 'granted' or self.appointment_required) and not self.scheduled_at:
            raise ValueError('Schedule an appointment before starting a request without unrestricted entry permission')
        return self

def defaults(row, residents):
    candidates = [r for r in residents if r['property_id']==row['property_id']]
    n = sum(ord(c) for c in row['id'])
    resident = candidates[n%len(candidates)]
    pte = ['granted','granted','unknown','denied'][n%4]
    stage = 'closed' if row['status']=='closed' else ['open','assigned','assigned','in_progress','on_hold'][n%5]
    tech = 'Unassigned' if stage=='open' else TECHNICIANS[1+n%(len(TECHNICIANS)-1)]
    if stage=='in_progress': pte='granted'
    descriptions = {
        'HVAC':['Heat not reaching thermostat setpoint','Furnace cycling frequently','Airflow weak in bedroom','Thermostat display blank'],
        'Plumbing':['Kitchen sink draining slowly','Toilet running continuously','Water leaking beneath bathroom vanity','Low water pressure at shower'],
        'Electrical':['Bedroom outlet not working','Hallway light flickering','Bathroom GFCI trips repeatedly','Ceiling fan not responding'],
        'Appliances':['Dishwasher leaves standing water','Refrigerator not cooling evenly','Dryer takes multiple cycles','Range burner not heating'],
        'Other':['Entry door latch sticks','Closet door off track','Window seal draft','Bathroom exhaust fan noisy']}
    created = datetime.fromisoformat(row['created_at'])
    anchor = datetime(2026,12,1,18,tzinfo=timezone.utc)
    scheduled = (anchor + timedelta(days=n%5,hours=n%7)).strftime('%Y-%m-%dT%H:%M') if stage in ('assigned','on_hold') and (pte!='granted' or n%3==0) else ''
    return dict(resident_id=resident['id'],stage=stage,technician=tech,pte=pte,appointment_required=pte!='granted',scheduled_at=scheduled,access_notes='Pet present; coordinate with resident before entry.' if resident['pets'] else ('Resident requested appointment.' if pte!='granted' else 'Confirm permission before entry.'),description=descriptions[row['category']][n%4],notes=('Repair completed; tested operation and documented resolution.' if stage=='closed' else 'Parts availability pending.' if stage=='on_hold' else 'Assigned for inspection.' if stage=='assigned' else 'Troubleshooting in progress.' if stage=='in_progress' else 'Awaiting triage.'))

def enrich(rows, engine=None):
    residents = directory([r['property_id'] for r in rows])
    saved = {}
    events = []
    if engine is not None:
        with engine.connect() as c:
            saved = {r['order_id']:json.loads(r['payload']) for r in c.execute(select(details)).mappings()}
            events = [dict(id=r['id'],order_id=r['order_id'],timestamp=r['timestamp'],action=r['action'],**json.loads(r['payload'])) for r in c.execute(select(history).order_by(history.c.timestamp.desc())).mappings()]
    return [{**r, **defaults(r,residents), **saved.get(r['id'],{})} for r in rows], residents, events

def save(engine, edit, order_id=None):
    if edit.technician not in ['Unassigned', *[p['name'] for p in technician_profiles(engine)]]:
        raise ValueError('Unknown technician')
    now = datetime.now(timezone.utc).isoformat()
    all_rows = read_orders(engine)
    residents = directory([r['property_id'] for r in all_rows] + [edit.property_id])
    if not any(r['id']==edit.resident_id and r['property_id']==edit.property_id for r in residents):
        raise ValueError('Resident must belong to selected property')
    if edit.property_id not in {r['property_id'] for r in all_rows}:
        raise ValueError('Unknown property')
    with engine.begin() as c:
        old = c.execute(select(orders).where(orders.c.id==order_id)).mappings().first() if order_id else None
        if order_id and old is None: raise KeyError(order_id)
        rid = order_id or 'WO-'+uuid4().hex[:10].upper()
        status = 'closed' if edit.stage=='closed' else 'open'
        closed = ((old['closed_at'] if old and old['closed_at'] else now) if status=='closed' else None)
        core = WorkOrder.model_validate(dict(id=rid,property_id=edit.property_id,category=edit.category,priority=edit.priority,status=status,created_at=old['created_at'] if old else now,closed_at=closed,cost=edit.cost)).model_dump(mode='json')
        extras = edit.model_dump(exclude={'property_id','category','priority','cost'})
        if old: c.execute(update(orders).where(orders.c.id==rid).values(**core))
        else: c.execute(insert(orders).values(**core))
        c.execute(delete(details).where(details.c.order_id==rid))
        c.execute(insert(details).values(order_id=rid,payload=json.dumps(extras)))
        c.execute(insert(history).values(id=uuid4().hex,order_id=rid,timestamp=now,action='updated' if old else 'created',payload=json.dumps({'stage':edit.stage,'technician':edit.technician,'pte':edit.pte})))
    return rid

def remove(engine, rid):
    with engine.begin() as c:
        if not c.execute(select(orders.c.id).where(orders.c.id==rid)).first(): raise KeyError(rid)
        c.execute(delete(details).where(details.c.order_id==rid))
        c.execute(delete(orders).where(orders.c.id==rid))
        c.execute(insert(history).values(id=uuid4().hex,order_id=rid,timestamp=datetime.now(timezone.utc).isoformat(),action='deleted',payload='{}'))
)
    role: str = Field(min_length=1,max_length=80)
    specialty: str = Field(min_length=1,max_length=80)
    email: str = Field(default='',max_length=120)
    availability: Literal['Available','On shift','Off shift','On leave']

def change_technician(engine, edit=None, old_name=None):
    current = {p['name']:p for p in technician_profiles(engine)}
    if old_name and old_name not in current: raise KeyError(old_name)
    if edit and (edit.name=='Unassigned' or (edit.name in current and edit.name!=old_name)):
        raise ValueError('Technician name already exists or is reserved')
    # Names are assignment keys in this demo: retain identity and historical attribution.
    if edit and old_name and edit.name!=old_name: raise ValueError('Existing technician name cannot change; edit profile details instead')
    if edit is None:
        rows, _, _ = enrich(read_orders(engine), engine)
        if any(r['technician']==old_name for r in rows):
            raise ValueError('Technician has work order history. Retain profile or mark On leave.')
    name=edit.name if edit else old_name
    with engine.begin() as c:
        c.execute(delete(profiles).where(profiles.c.name==name))
        c.execute(insert(profiles).values(name=name,payload=json.dumps(edit.model_dump() if edit else {'deleted':True})))
    return name

def directory(properties):
    residents = []
    for p in sorted(set(properties)):
        for i in range(1, 17):
            rid = f'{p}-R{i:02}'
            residents.append(dict(id=rid, property_id=p, unit=f'{(i-1)//4+1}{(i-1)%4+1:02}', name=f'Demo Resident {p[2:]}-{i:02}', email=f'{rid.lower()}@example.invalid', contact='Email', pets=i%5==0))
    return residents

class MaintenanceEdit(BaseModel):
    property_id: str
    resident_id: str
    category: Literal['HVAC','Plumbing','Electrical','Appliances','Other']
    priority: Literal['normal','urgent']
    stage: Literal['open','assigned','in_progress','on_hold','closed']
    technician: str
    pte: Literal['unknown','granted','denied']
    appointment_required: bool = False
    scheduled_at: str = Field(default='', max_length=32)
    access_notes: str = Field(default='', max_length=500)
    description: str = Field(min_length=1, max_length=1000)
    notes: str = Field(default='', max_length=2000)
    cost: float = Field(ge=0, allow_inf_nan=False)
    @model_validator(mode='after')
    def validate_access(self):
        if self.technician not in TECHNICIANS:
            raise ValueError('Unknown technician')
        if self.stage in ('assigned','in_progress') and self.technician == 'Unassigned':
            raise ValueError('Assign a technician first')
        if self.scheduled_at:
            datetime.fromisoformat(self.scheduled_at)
        if self.stage == 'in_progress' and (self.pte != 'granted' or self.appointment_required) and not self.scheduled_at:
            raise ValueError('Schedule an appointment before starting a request without unrestricted entry permission')
        return self

def defaults(row, residents):
    candidates = [r for r in residents if r['property_id']==row['property_id']]
    n = sum(ord(c) for c in row['id'])
    resident = candidates[n%len(candidates)]
    pte = ['granted','granted','unknown','denied'][n%4]
    return dict(resident_id=resident['id'], stage=row['status'], technician='Unassigned' if row['status']=='open' else TECHNICIANS[1+n%4], pte=pte, appointment_required=pte!='granted', scheduled_at='', access_notes='Demo pet present; coordinate with resident.' if resident['pets'] else '', description=f"{row['category']} service request for unit {resident['unit']}.", notes='',)

def enrich(rows, engine=None):
    residents = directory([r['property_id'] for r in rows])
    saved = {}
    events = []
    if engine is not None:
        with engine.connect() as c:
            saved = {r['order_id']:json.loads(r['payload']) for r in c.execute(select(details)).mappings()}
            events = [dict(id=r['id'],order_id=r['order_id'],timestamp=r['timestamp'],action=r['action'],**json.loads(r['payload'])) for r in c.execute(select(history).order_by(history.c.timestamp.desc())).mappings()]
    return [{**r, **defaults(r,residents), **saved.get(r['id'],{})} for r in rows], residents, events

def save(engine, edit, order_id=None):
    now = datetime.now(timezone.utc).isoformat()
    all_rows = read_orders(engine)
    residents = directory([r['property_id'] for r in all_rows] + [edit.property_id])
    if not any(r['id']==edit.resident_id and r['property_id']==edit.property_id for r in residents):
        raise ValueError('Resident must belong to selected property')
    if edit.property_id not in {r['property_id'] for r in all_rows}:
        raise ValueError('Unknown property')
    with engine.begin() as c:
        old = c.execute(select(orders).where(orders.c.id==order_id)).mappings().first() if order_id else None
        if order_id and old is None: raise KeyError(order_id)
        rid = order_id or 'WO-'+uuid4().hex[:10].upper()
        status = 'closed' if edit.stage=='closed' else 'open'
        closed = ((old['closed_at'] if old and old['closed_at'] else now) if status=='closed' else None)
        core = WorkOrder.model_validate(dict(id=rid,property_id=edit.property_id,category=edit.category,priority=edit.priority,status=status,created_at=old['created_at'] if old else now,closed_at=closed,cost=edit.cost)).model_dump(mode='json')
        extras = edit.model_dump(exclude={'property_id','category','priority','cost'})
        if old: c.execute(update(orders).where(orders.c.id==rid).values(**core))
        else: c.execute(insert(orders).values(**core))
        c.execute(delete(details).where(details.c.order_id==rid))
        c.execute(insert(details).values(order_id=rid,payload=json.dumps(extras)))
        c.execute(insert(history).values(id=uuid4().hex,order_id=rid,timestamp=now,action='updated' if old else 'created',payload=json.dumps({'stage':edit.stage,'technician':edit.technician,'pte':edit.pte})))
    return rid

def remove(engine, rid):
    with engine.begin() as c:
        if not c.execute(select(orders.c.id).where(orders.c.id==rid)).first(): raise KeyError(rid)
        c.execute(delete(details).where(details.c.order_id==rid))
        c.execute(delete(orders).where(orders.c.id==rid))
        c.execute(insert(history).values(id=uuid4().hex,order_id=rid,timestamp=datetime.now(timezone.utc).isoformat(),action='deleted',payload='{}'))
