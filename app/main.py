"""Maintenance demonstration API and same-origin dashboard."""
from contextlib import asynccontextmanager
from pathlib import Path
from fastapi import FastAPI, Query, HTTPException, Request
from app.security import install_security
from app.hardening import HardeningMiddleware
from app.module_store import validate
from app.observability import Telemetry, ObservabilityMiddleware
import logging
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError
from app.db import make_engine, initialize, read_orders
from app.analytics import summarize
from app.module_store import SCHEMAS, Write, read_module, write_module, Conflict, audit_events
from app.maintenance import maintenance_seed
from app.resources import resource_seed
from pydantic import ValidationError
from app.dashboard import dashboard_payload
from app.operations import MaintenanceEdit, save, remove, TechnicianEdit, change_technician, technician_profiles, TECHNICIANS

STATIC = Path(__file__).parent / 'static'

def create_app(engine=None, auth_mode=None, token_verifier=None):
    engine = engine if engine is not None else make_engine()
    @asynccontextmanager
    async def lifespan(application):
        initialize(engine)
        yield
    api = FastAPI(title='PropertyOps Intelligence', version='1.0.0', lifespan=lifespan)
    install_security(api,auth_mode,token_verifier)
    logging.getLogger('propertyops.http').setLevel(logging.INFO)
    telemetry=Telemetry()
    api.add_middleware(HardeningMiddleware)
    api.add_middleware(ObservabilityMiddleware,telemetry=telemetry)
    api.mount('/static', StaticFiles(directory=STATIC), name='static')

    @api.get('/', include_in_schema=False)
    def dashboard():
        return FileResponse(STATIC / 'index.html')

    @api.get('/livez', include_in_schema=False)
    def liveness():
        return {'status':'ok'}

    @api.get('/api/metrics')
    def metrics():
        return {'scope':'current process since startup','http':telemetry.snapshot()}

    @api.get('/api/health')
    def health():
        try:
            with engine.connect() as connection:
                connection.execute(text('SELECT 1'))
        except SQLAlchemyError:
            raise HTTPException(503, 'Database unavailable')
        return {'status':'ok'}

    @api.get('/api/dashboard')
    def dashboard_data():
        return dashboard_payload(read_orders(engine), engine)

    def module_default(name):
        properties={r['property_id'] for r in read_orders(engine)}
        if name=='maintenance': return maintenance_seed(properties,TECHNICIANS)
        if name=='resources': return resource_seed(properties)
        return {'resolution':90,'access':85,'tasks':[]}

    @api.get('/api/modules/{name}')
    def get_module(name: str):
        if name not in SCHEMAS: raise HTTPException(404,'Unknown module')
        return read_module(engine,name,module_default(name))

    @api.get('/api/modules/{name}/audit')
    def module_history(name: str, limit: int = Query(50, ge=1, le=200)):
        if name not in SCHEMAS: raise HTTPException(404,'Unknown module')
        return audit_events(engine,name,limit)

    @api.put('/api/modules/{name}')
    def put_module(name: str, edit: Write, request: Request):
        if name not in SCHEMAS: raise HTTPException(404,'Unknown module')
        try:
            payload=validate(name,edit.payload)
            known_properties={r['property_id'] for r in read_orders(engine)}
            known_technicians={'Unassigned',*[p['name'] for p in technician_profiles(engine)]}
            for records in payload.values():
                if isinstance(records,list):
                    for record in records:
                        if 'property_id' in record and record['property_id'] not in known_properties:
                            raise ValueError('Unknown property in module')
                        if 'technician' in record and record['technician'] not in known_technicians:
                            raise ValueError('Unknown technician in module')
            return write_module(engine,name,edit.revision,payload,actor=request.state.actor)
        except Conflict as exc: raise HTTPException(409,str(exc)) from exc
        except (ValueError,ValidationError) as exc: raise HTTPException(422,str(exc)) from exc

    @api.get('/api/technicians')
    def list_technicians():
        return technician_profiles(engine)

    @api.post('/api/technicians', status_code=201)
    def add_technician(edit: TechnicianEdit):
        try: return {'name': change_technician(engine, edit)}
        except ValueError as exc: raise HTTPException(422, str(exc)) from exc

    @api.put('/api/technicians/{name}')
    def edit_technician(name: str, edit: TechnicianEdit):
        try: return {'name': change_technician(engine, edit, name)}
        except KeyError: raise HTTPException(404, 'Unknown technician')
        except ValueError as exc: raise HTTPException(422, str(exc)) from exc

    @api.delete('/api/technicians/{name}')
    def delete_technician(name: str):
        try:
            maintenance=read_module(engine,'maintenance',module_default('maintenance'))['payload']
            if any(r['technician']==name for kind in ('turns','preventive') for r in maintenance[kind]):
                raise ValueError('Technician has maintenance assignments; reassign them first')
            return {'name': change_technician(engine, old_name=name)}
        except KeyError: raise HTTPException(404, 'Unknown technician')
        except ValueError as exc: raise HTTPException(409, str(exc)) from exc

    @api.post('/api/work-orders', status_code=201)
    def create_order(edit: MaintenanceEdit):
        try: rid = save(engine, edit)
        except ValueError as exc: raise HTTPException(422, str(exc)) from exc
        return {'id': rid}

    @api.put('/api/work-orders/{rid}')
    def update_order(rid: str, edit: MaintenanceEdit):
        try: save(engine, edit, rid)
        except KeyError: raise HTTPException(404, 'Unknown work order')
        except ValueError as exc: raise HTTPException(422, str(exc)) from exc
        return {'id': rid}

    @api.delete('/api/work-orders/{rid}')
    def delete_order(rid: str):
        try: remove(engine, rid)
        except KeyError: raise HTTPException(404, 'Unknown work order')
        return {'id': rid}

    @api.get('/case-study/', include_in_schema=False)
    def case_study():
        return FileResponse(STATIC / 'case-study.html')

    @api.get('/data-platform/', include_in_schema=False)
    def data_platform_page():
        return FileResponse(STATIC / 'data-platform.html')

    @api.get('/api/data-platform')
    def data_platform_status():
        from data_platform.serving import load_manifest
        try:
            data = load_manifest()
        except (OSError, ValueError, KeyError, TypeError, AttributeError):
            return {'available': False}
        return {'available': True, 'validated_orders': data['validated_orders'],
                'aggregate_rows': len(data['metrics']), 'published_at': data['published_at'],
                'source_sha256': data['source_sha256'], 'grain': data['grain']}

    @api.get('/copilot/', include_in_schema=False)
    def copilot_page():
        return FileResponse(STATIC / 'copilot.html')

    @api.get('/api/copilot/{topic}')
    async def copilot(topic: str, source: str = Query("operational", pattern="^(operational|gold)$")):
        from app.copilot import evidence, interpret, QUESTIONS
        from starlette.concurrency import run_in_threadpool
        if topic not in QUESTIONS:
            raise HTTPException(404, 'Unsupported question')
        if source == "gold":
            from data_platform.client import query_gold
            try:
                report = await query_gold(topic)
            except Exception:
                logging.getLogger(__name__).exception("Gold MCP query failed")
                raise HTTPException(503, "Gold MCP source unavailable. Publish a snapshot and install MCP dependencies.") from None
        else:
            report = await run_in_threadpool(lambda: evidence(read_orders(engine), topic))
        interpretation = await run_in_threadpool(interpret, report)
        return {'report': report, **interpretation}

    @api.get('/api/properties')
    def properties():
        return sorted({row['property_id'] for row in read_orders(engine)})

    @api.get('/api/summary')
    def summary(property_id: str | None = Query(default=None, max_length=80)):
        return summarize(read_orders(engine, property_id))

    @api.get('/api/work-orders')
    def work_orders(property_id: str | None = Query(default=None, max_length=80),
                    limit: int = Query(25, ge=1, le=100), offset: int = Query(0, ge=0)):
        rows = read_orders(engine, property_id)
        return {'total':len(rows), 'items':rows[offset:offset+limit]}
    return api

app = create_app()
