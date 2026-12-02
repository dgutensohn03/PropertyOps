"""Opt-in single-portfolio Entra bearer authentication for API clients.

No browser login flow or tenant/property isolation is implemented here.
"""
import os
from dataclasses import dataclass
from uuid import UUID
import jwt
from fastapi import Request
from starlette.responses import JSONResponse

ROLES={"PropertyOps.Manager","PropertyOps.Supervisor","PropertyOps.Analyst"}
@dataclass(frozen=True)
class Principal:
    subject: str
    roles: frozenset[str]

class EntraVerifier:
    def __init__(self,tenant,audience):
        self.tenant=str(UUID(tenant))
        self.audience=str(UUID(audience))
        self.issuer=f"https://login.microsoftonline.com/{self.tenant}/v2.0"
        self.keys=jwt.PyJWKClient(f"https://login.microsoftonline.com/{self.tenant}/discovery/v2.0/keys",timeout=5)
    def __call__(self,token):
        key=self.keys.get_signing_key_from_jwt(token)
        claims=jwt.decode(token,key.key,algorithms=["RS256"],audience=self.audience,issuer=self.issuer,
                          options={"require":["exp","iat","nbf","iss","aud","tid","oid"]})
        if claims["tid"]!=self.tenant or claims.get("ver")!="2.0" or "access_as_user" not in claims.get("scp","").split():
            raise jwt.InvalidTokenError("Expected a delegated v2 access token")
        roles=claims.get("roles",[])
        if not isinstance(roles,list) or not all(isinstance(r,str) for r in roles):
            raise jwt.InvalidTokenError("Invalid roles")
        return Principal(str(UUID(claims["oid"])),frozenset(roles)&ROLES)

def permission(principal,method,path):
    roles=principal.roles
    if path=="/api/metrics":
        return "PropertyOps.Manager" in roles and method in ("GET","HEAD")
    if method in ("GET","HEAD"):
        return bool(roles)
    if "PropertyOps.Manager" in roles:
        return True
    if "PropertyOps.Supervisor" in roles:
        return path=="/api/work-orders" or path.startswith("/api/work-orders/") or path=="/api/modules/maintenance"
    return False

def install_security(api,mode=None,verifier=None):
    mode=mode or os.getenv("PROPERTYOPS_AUTH_MODE","demo")
    if mode not in ("demo","entra"): raise ValueError("Invalid PROPERTYOPS_AUTH_MODE")
    if mode=="entra" and verifier is None:
        verifier=EntraVerifier(os.environ["ENTRA_TENANT_ID"],os.environ["ENTRA_API_CLIENT_ID"])
    @api.middleware("http")
    async def protect(request:Request,call_next):
        path=request.url.path
        if mode=="entra" and path.startswith("/api/") and path!="/api/health":
            from starlette.concurrency import run_in_threadpool
            scheme,_,token=request.headers.get("Authorization","").partition(" ")
            if scheme.lower()!="bearer" or not token or len(token)>16384:
                return JSONResponse({"detail":"Bearer token required"},401,headers={"WWW-Authenticate":"Bearer"})
            try:
                principal=await run_in_threadpool(verifier,token)
            except (jwt.PyJWTError,ValueError,TypeError,KeyError):
                return JSONResponse({"detail":"Invalid access token"},401,headers={"WWW-Authenticate":"Bearer"})
            if not permission(principal,request.method,path):
                return JSONResponse({"detail":"Role does not permit this action"},403)
            request.state.actor=principal.subject
        else:
            request.state.actor="local-demo"
        response=await call_next(request)
        if path.startswith("/api/"):
            response.headers["Cache-Control"]="no-store"
        return response
