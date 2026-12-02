from fastapi.testclient import TestClient
from app.main import create_app
from app.db import make_engine
from app.bootstrap import seed_empty

def test_module_revision(tmp_path):
    engine=make_engine(f"sqlite:///{tmp_path/'module.db'}")
    with TestClient(create_app(engine)) as c:
        url="/api/modules/planning"
        first=c.get(url).json()
        assert first["revision"]==0
        data={"revision":0,"payload":{"resolution":95,"access":90,"tasks":[]}}
        assert c.put(url,json=data).json()["revision"]==1
        assert c.put(url,json=data).status_code==409
        assert c.get(url).json()["payload"]["resolution"]==95
        data["revision"]=1
        data["payload"]["resolution"]=101
        assert c.put(url,json=data).status_code==422
        assert c.get(url).json()["revision"]==1
    with TestClient(create_app(engine)) as c:
        assert c.get(url).json()["revision"]==1

def test_bootstrap(tmp_path):
    engine=make_engine(f"sqlite:///{tmp_path/'seed.db'}")
    assert seed_empty(engine)>0
    assert seed_empty(engine)==0
