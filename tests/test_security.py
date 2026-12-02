import jwt
from fastapi.testclient import TestClient
from app.main import create_app
from app.db import make_engine
from app.security import Principal, permission

def verify(token):
    if token not in ("manager","supervisor","analyst"):
        raise jwt.InvalidTokenError()
    return Principal("test-"+token,frozenset({"PropertyOps."+token.title()}))

def test_protected_api(tmp_path):
    engine=make_engine(f"sqlite:///{tmp_path/'auth.db'}")
    with TestClient(create_app(engine,auth_mode="entra",token_verifier=verify)) as c:
        assert c.get("/api/health").status_code==200
        assert c.get("/api/dashboard").status_code==401
        assert c.get("/api/modules/planning",headers={"Authorization":"Bearer wrong"}).status_code==401
        analyst={"Authorization":"Bearer analyst"}
        manager={"Authorization":"Bearer manager"}
        assert c.get("/api/modules/planning",headers=analyst).status_code==200
        data={"revision":0,"payload":{"resolution":90,"access":85,"tasks":[]}}
        assert c.put("/api/modules/planning",json=data,headers=analyst).status_code==403
        assert c.put("/api/modules/planning",json=data,headers=manager).status_code==200
        assert c.get("/api/modules/planning/audit",headers=manager).json()[0]["actor"]=="test-manager"
        assert c.get("/api/modules/planning",headers=manager).headers["Cache-Control"]=="no-store"
    engine.dispose()

def test_supervisor_scope():
    p=Principal("test",frozenset({"PropertyOps.Supervisor"}))
    assert permission(p,"PUT","/api/modules/maintenance")
    assert not permission(p,"PUT","/api/modules/resources")
    assert not permission(p,"DELETE","/api/technicians/Alex")
    assert not permission(Principal("test",frozenset()),"GET","/api/dashboard")
