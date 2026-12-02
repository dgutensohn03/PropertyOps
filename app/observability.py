"""Process-local HTTP telemetry without request bodies, credentials or record IDs."""
import json
import logging
from collections import Counter
from datetime import datetime, timezone
from threading import Lock
from time import perf_counter
from uuid import uuid4
from starlette.responses import JSONResponse

logger = logging.getLogger("propertyops.http")

class Telemetry:
    def __init__(self):
        self.lock=Lock()
        self.counts=Counter()
        self.duration=Counter()
    def record(self,method,route,status,elapsed):
        key=(method,route,status)
        with self.lock:
            self.counts[key]+=1
            self.duration[key]+=elapsed
    def snapshot(self):
        with self.lock:
            return [{"method":m,"route":r,"status":s,"requests":n,"mean_ms":round(self.duration[(m,r,s)]/n,2)} for (m,r,s),n in sorted(self.counts.items())]

class ObservabilityMiddleware:
    def __init__(self,app,telemetry):
        self.app=app
        self.telemetry=telemetry
    async def __call__(self,scope,receive,send):
        if scope["type"]!="http":
            return await self.app(scope,receive,send)
        request_id=str(uuid4())
        start=perf_counter()
        status=500
        sent=False
        method=scope.get("method","OTHER")
        if method not in {"GET","HEAD","POST","PUT","PATCH","DELETE","OPTIONS"}:
            method="OTHER"
        scope.setdefault("state",{})["request_id"]=request_id
        async def wrapped(message):
            nonlocal status,sent
            if message["type"]=="http.response.start":
                status=message["status"]
                message["headers"]=[(k,v) for k,v in message.get("headers",[]) if k.lower()!=b"x-request-id"]+[(b"x-request-id",request_id.encode())]
                sent=True
            await send(message)
        try:
            await self.app(scope,receive,wrapped)
        except Exception:
            if sent:
                raise
            response=JSONResponse({"detail":"Internal server error","request_id":request_id},status_code=500)
            await response(scope,receive,wrapped)
        finally:
            route=getattr(scope.get("route"),"path",None) or ("static" if scope.get("path","").startswith("/static/") else "unmatched")
            elapsed=(perf_counter()-start)*1000
            self.telemetry.record(method,route,status,elapsed)
            event={"event":"http_request","timestamp":datetime.now(timezone.utc).isoformat(),"request_id":request_id,"method":method,"route":route,"status":status,"duration_ms":round(elapsed,2)}
            logger.log(logging.ERROR if status>=500 else logging.WARNING if status in (401,403,409,429) else logging.INFO,json.dumps(event,separators=(",",":")))
