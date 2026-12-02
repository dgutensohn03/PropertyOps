"""Run the same UI against a temporary local SQL-backed FastAPI server."""
import threading
import time
import socket
import pytest
import uvicorn
from app.main import create_app
from app.db import make_engine
from app.bootstrap import seed_empty

pytest.importorskip("pytest_playwright")

@pytest.fixture
def api_url(tmp_path):
    engine=make_engine(f"sqlite:///{tmp_path/'browser.db'}")
    seed_empty(engine)
    sock=socket.socket()
    sock.bind(("127.0.0.1",0))
    port=sock.getsockname()[1]
    sock.close()
    server=uvicorn.Server(uvicorn.Config(create_app(engine),host="127.0.0.1",port=port,log_level="warning"))
    thread=threading.Thread(target=server.run,daemon=True)
    thread.start()
    for _ in range(100):
        if server.started: break
        time.sleep(.05)
    assert server.started
    yield f"http://127.0.0.1:{port}"
    server.should_exit=True
    thread.join(timeout=10)
    engine.dispose()

def test_api_module_persistence(page,api_url):
    page.goto(api_url+"/#inventory")
    page.locator("#app").wait_for(state="visible")
    page.get_by_role("button",name="Adjust stock",exact=True).first.click()
    page.locator("#stock-qty").fill("2")
    page.locator("#stock-reason").fill("API regression delivery")
    page.get_by_role("button",name="Record movement",exact=True).click()
    page.get_by_text("API regression delivery",exact=True).wait_for()
    response=page.request.get(api_url+"/api/modules/resources").json()
    assert response["revision"]==1
    assert response["payload"]["transactions"][-1]["reason"]=="API regression delivery"
    page.reload()
    page.get_by_text("API regression delivery",exact=True).wait_for()
