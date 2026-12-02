from fastapi.testclient import TestClient
from app.db import make_engine
from app.main import create_app
from app.bootstrap import seed_empty
from app.security import Principal, permission

def test_security_headers_and_limits(tmp_path):
    engine=make_engine(f"sqlite:///{tmp_path/'limits.db'}")
    with TestClient(create_app(engine,auth_mode="demo")) as c:
        r=c.get("/api/health")
        assert r.headers["x-content-type-options"]=="nosniff"
        assert r.headers["x-frame-options"]=="DENY"
        assert r.headers["cache-control"]=="no-store"
        r=c.put("/api/modules/planning",content=b"x"*(4*1024*1024+1))
        assert r.status_code==413
        assert r.headers["x-request-id"]
    engine.dispose()

def test_module_references(tmp_path):
    engine=make_engine(f"sqlite:///{tmp_path/'references.db'}")
    seed_empty(engine)
    with TestClient(create_app(engine,auth_mode="demo")) as c:
        data=c.get("/api/modules/maintenance").json()
        data["payload"]["turns"][0]["technician"]="Unknown person"
        assert c.put("/api/modules/maintenance",json=data).status_code==422
        data=c.get("/api/modules/maintenance").json()
        data["payload"]["turns"][0]["property_id"]="unknown"
        assert c.put("/api/modules/maintenance",json=data).status_code==422
        assert c.get("/api/modules/maintenance").json()["revision"]==0
    engine.dispose()

def test_permission_boundary():
    principal=Principal("demo",frozenset({"PropertyOps.Supervisor"}))
    assert not permission(principal,"PUT","/api/work-orders-other")
