import json
import logging
from fastapi.testclient import TestClient
from app.main import create_app
from app.db import make_engine
from app.security import Principal

def test_request_tracking(tmp_path,caplog):
    engine=make_engine(f"sqlite:///{tmp_path/'telemetry.db'}")
    with TestClient(create_app(engine,auth_mode="demo")) as c:
        with caplog.at_level(logging.INFO,logger="propertyops.http"):
            r=c.get("/api/health?private=do-not-log")
            assert r.status_code==200
            assert r.headers["x-request-id"]
            assert c.get("/livez").status_code==200
            assert c.get("/api/not-a-route-secret").status_code==404
            events=[json.loads(x.message) for x in caplog.records if x.name=="propertyops.http"]
            assert any(x["request_id"]==r.headers["x-request-id"] for x in events)
            assert "do-not-log" not in str(events)
            assert "not-a-route-secret" not in str(events)
        metrics=c.get("/api/metrics").json()["http"]
        assert any(x["route"]=="/api/health" and x["requests"]==1 for x in metrics)
    engine.dispose()

def test_metrics_permissions(tmp_path):
    engine=make_engine(f"sqlite:///{tmp_path/'secure.db'}")
    def verifier(token):
        return Principal("test",frozenset({"PropertyOps."+token}))
    with TestClient(create_app(engine,auth_mode="entra",token_verifier=verifier)) as c:
        assert c.get("/api/metrics").status_code==401
        assert c.get("/api/metrics",headers={"Authorization":"Bearer Analyst"}).status_code==403
        assert c.get("/api/metrics",headers={"Authorization":"Bearer Manager"}).status_code==200
    engine.dispose()
