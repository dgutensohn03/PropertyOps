"""Bound API request bodies and add baseline browser response protections."""
from starlette.responses import JSONResponse

class HardeningMiddleware:
    def __init__(self, app, max_body=4*1024*1024):
        self.app=app
        self.max_body=max_body

    async def __call__(self, scope, receive, send):
        if scope["type"]!="http":
            return await self.app(scope,receive,send)
        async def protected_send(message):
            if message["type"]=="http.response.start":
                headers=message.setdefault("headers",[])
                headers.extend([(b"x-content-type-options",b"nosniff"),(b"x-frame-options",b"DENY"),(b"referrer-policy",b"no-referrer"),(b"permissions-policy",b"camera=(), microphone=(), geolocation=()")])
                if scope.get("path","").startswith("/api/"):
                    headers[:]=[(k,v) for k,v in headers if k.lower()!=b"cache-control"]
                    headers.append((b"cache-control",b"no-store"))
            await send(message)
        if scope.get("path","").startswith("/api/") and scope.get("method") in ("POST","PUT","PATCH","DELETE"):
            chunks=[]
            size=0
            while True:
                message=await receive()
                if message["type"]=="http.disconnect":
                    return
                if message["type"]!="http.request":
                    continue
                body=message.get("body",b"")
                size+=len(body)
                if size>self.max_body:
                    return await JSONResponse({"detail":"Request body too large"},413)(scope,receive,protected_send)
                chunks.append(body)
                if not message.get("more_body",False):
                    break
            delivered=False
            async def replay():
                nonlocal delivered
                if not delivered:
                    delivered=True
                    return {"type":"http.request","body":b"".join(chunks),"more_body":False}
                return await receive()
            return await self.app(scope,replay,protected_send)
        return await self.app(scope,receive,protected_send)
