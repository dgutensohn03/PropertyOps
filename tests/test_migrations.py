from alembic.config import Config
from alembic import command
from sqlalchemy import inspect, select
from app.db import make_engine
from app.module_store import write_module, read_module, audit_events, Conflict
import pytest

def test_migration_and_audit(tmp_path,monkeypatch):
    url=f"sqlite:///{tmp_path/'migration.db'}"
    monkeypatch.setenv("DATABASE_URL",url)
    cfg=Config("alembic.ini")
    command.upgrade(cfg,"head")
    engine=make_engine(url)
    assert "module_audit" in inspect(engine).get_table_names()
    p={"resolution":90,"access":85,"tasks":[]}
    write_module(engine,"planning",0,p)
    write_module(engine,"planning",1,{**p,"access":95})
    with pytest.raises(Conflict): write_module(engine,"planning",1,p)
    assert len(audit_events(engine,"planning"))==2
    assert audit_events(engine,"planning")[0]["changes"]["access"]=={"before":85,"after":95}
    command.upgrade(cfg,"head")
    assert read_module(engine,"planning",{})["revision"]==2
    engine.dispose()
