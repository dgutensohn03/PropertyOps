"""Smoke check for isolated fictional Compose database; standard library only."""
import json
import sys
from urllib.request import Request, urlopen
BASE="http://127.0.0.1:8000"

def request(path, payload=None):
    body=json.dumps(payload).encode() if payload is not None else None
    req=Request(BASE+path,data=body,method="PUT" if body is not None else "GET",headers={"Content-Type":"application/json"})
    with urlopen(req,timeout=30) as response:
        return json.load(response)

assert request("/livez")["status"]=="ok"
assert request("/api/health")["status"]=="ok"
assert request("/api/work-orders")["total"]>0
path="/api/modules/planning"
if sys.argv[1]=="write":
    state=request(path)
    result=request(path,{"revision":state["revision"],"payload":{**state["payload"],"resolution":93}})
    assert result["revision"]==state["revision"]+1
elif sys.argv[1]=="verify":
    state=request(path)
    assert state["revision"]>0 and state["payload"]["resolution"]==93
    assert request(path+"/audit")[0]["revision"]==state["revision"]
else:
    raise SystemExit("Expected write or verify")
print("Container smoke check passed")
