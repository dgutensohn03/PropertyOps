import json
from pathlib import Path
import pytest
from fastapi.testclient import TestClient
from app.seed import generate
from app.etl import transform, ingest
from app.db import make_engine, read_orders
from app.analytics import summarize
from app.main import create_app

@pytest.fixture
def dataset(tmp_path):
    engine=make_engine(f'sqlite:///{tmp_path / "test.db"}')
    path=tmp_path/'data.json'
    path.write_text(json.dumps(generate(50)))
    ingest(engine,path)
    yield engine,path
    engine.dispose()

def test_seed_reproducible():
    assert generate(5)==generate(5)

def test_snapshot_idempotent(dataset):
    engine,path=dataset
    ingest(engine,path)
    assert len(read_orders(engine))==50

def test_invalid_snapshot_preserves_existing(dataset):
    engine,path=dataset
    row=generate(1)[0]
    path.write_text(json.dumps([row,row]))
    with pytest.raises(ValueError,match='duplicate'):
        ingest(engine,path)
    assert len(read_orders(engine))==50

@pytest.mark.parametrize('change',[{'cost':-1},{'created_at':'2026-01-01T00:00:00'},{'status':'closed','closed_at':None},{'status':'closed','closed_at':'2020-01-01T00:00:00Z'}])
def test_validation(change):
    with pytest.raises(ValueError):
        transform([{**generate(1)[0],**change}])

def test_summary_known_values():
    base=generate(1)[0]
    rows=transform([{**base,'id':'1','status':'closed','created_at':'2026-01-01T00:00:00Z','closed_at':'2026-01-02T00:00:00Z','cost':50},{**base,'id':'2','status':'open','closed_at':None,'cost':0}])
    result=summarize(rows)
    assert result['resolution_rate']==50
    assert result['average_hours']==24
    assert result['total_cost']==50

def test_empty_and_open_only():
    assert summarize([])['resolution_rate'] is None
    rows=transform([{**generate(1)[0],'status':'open','closed_at':None}])
    assert summarize(rows)['average_hours'] is None

def test_csv_import(tmp_path):
    import csv
    path=tmp_path/'demo.csv'
    rows=generate(4)
    with path.open('w',newline='') as stream:
        writer=csv.DictWriter(stream,fieldnames=list(rows[0]))
        writer.writeheader();writer.writerows(rows)
    engine=make_engine(f'sqlite:///{tmp_path / "csv.db"}')
    assert ingest(engine,path)==4
    engine.dispose()

def test_api(dataset):
    engine,_=dataset
    with TestClient(create_app(engine)) as client:
        assert client.get('/api/health').json()=={'status':'ok'}
        assert client.get('/').status_code==200
        assert client.get('/api/summary').json()['total']==50
        prop=client.get('/api/properties').json()[0]
        filtered=client.get('/api/summary',params={'property_id':prop}).json()
        assert filtered['total']==len(read_orders(engine,prop))
        assert len(client.get('/api/work-orders?limit=3').json()['items'])==3
        assert client.get('/api/work-orders?limit=101').status_code==422
        assert client.get('/api/summary?property_id=missing').json()['total']==0
