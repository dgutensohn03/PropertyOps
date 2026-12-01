from fastapi.testclient import TestClient
from app.main import create_app
from app.db import make_engine, initialize, replace_snapshot
from app.seed import generate
from app.etl import transform

def test_edit_and_history(tmp_path):
    engine=make_engine(f'sqlite:///{tmp_path / "ops.db"}')
    initialize(engine)
    replace_snapshot(engine,transform(generate(30)))
    with TestClient(create_app(engine)) as c:
        data=c.get('/api/dashboard').json()
        row=data['records'][0]
        keys=['property_id','resident_id','category','priority','stage','technician','pte','appointment_required','scheduled_at','access_notes','description','notes','cost']
        edit={k:row[k] for k in keys}
        edit.update(stage='assigned',technician='Alex Morgan',notes='Synthetic test')
        assert c.put('/api/work-orders/'+row['id'],json=edit).status_code==200
        result=c.get('/api/dashboard').json()
        assert result['history'][0]['action']=='updated'
        assert next(r for r in result['records'] if r['id']==row['id'])['notes']=='Synthetic test'
        edit.update(stage='in_progress',pte='denied',scheduled_at='')
        assert c.put('/api/work-orders/'+row['id'],json=edit).status_code==422
        edit.update(stage='open')
        created=c.post('/api/work-orders',json=edit)
        assert created.status_code==201
        assert c.delete('/api/work-orders/'+created.json()['id']).status_code==200
    engine.dispose()
