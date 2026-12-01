from fastapi.testclient import TestClient
from app.main import create_app
from app.db import make_engine, initialize, replace_snapshot
from app.seed import generate
from app.etl import transform
from app.dashboard import dashboard_payload

def test_active_demo():
    data=dashboard_payload(transform(generate()))
    stages={r['stage'] for r in data['records']}
    assert {'assigned','in_progress','on_hold','closed','open'} <= stages
    assert any(r['scheduled_at'] for r in data['records'])
    assert any(r['month']=='2026-12' or r['month']=='2026-11' for r in data['records'])

def test_technician_crud(tmp_path):
    engine=make_engine(f'sqlite:///{tmp_path / "team.db"}')
    initialize(engine)
    replace_snapshot(engine,transform(generate()))
    with TestClient(create_app(engine)) as client:
        profile=dict(name='Demo New Tech',role='Technician',specialty='General',email='demo@example.invalid',availability='Available')
        assert client.post('/api/technicians',json=profile).status_code==201
        assert client.post('/api/technicians',json=profile).status_code==422
        profile['availability']='On leave'
        assert client.put('/api/technicians/Demo New Tech',json=profile).status_code==200
        assert any(p['name']==profile['name'] and p['availability']=='On leave' for p in client.get('/api/technicians').json())
        assert client.delete('/api/technicians/Demo New Tech').status_code==200
        assigned=next(r['technician'] for r in client.get('/api/dashboard').json()['records'] if r['technician']!='Unassigned')
        assert client.delete('/api/technicians/'+assigned).status_code==409
    engine.dispose()
