"""Synthetic directory, validated maintenance updates and transactional history."""
from datetime import datetime, timezone
from typing import Literal
from uuid import uuid4
from pydantic import BaseModel, Field, model_validator
from sqlalchemy import Table, Column, String, Text, select, insert, update, delete
from app.db import metadata, orders, read_orders
from app.models import WorkOrder
import json

details = Table('work_order_details', metadata, Column('order_id', String(80), primary_key=True), Column('payload', Text, nullable=False))
history = Table('maintenance_history', metadata, Column('id', String(80), primary_key=True), Column('order_id', String(80), nullable=False), Column('timestamp', String(40), nullable=False), Column('action', String(30), nullable=False), Column('payload', Text, nullable=False))

TECHNICIANS = ['Unassigned', 'Alex Morgan', 'Jamie Rivera', 'Taylor Brooks', 'Jordan Lee']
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
