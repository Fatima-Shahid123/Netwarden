from contextlib import asynccontextmanager
from fastapi import FastAPI,Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException
from app.database import Base,engine
from app.responses import fail
#from app.routers import admin, auth, connections, devices, system

from app.routers import connections, system


@asynccontextmanager
async def lifespan(app: FastAPI):
    try:
        #create tables on first run
        Base.metadata.create_all(engine)  
    except Exception as exc:  
        # DB down at startup:app still starts and /health shows false
        print(f"WARNING: could not create tables: {exc}")
    yield


app = FastAPI(title="NetWarden API", version="1.0.0", lifespan=lifespan)


@app.exception_handler(RequestValidationError)
async def validation_handler(request:Request,exc:RequestValidationError):
    details = [
        {"field":".".join(str(p) for p in err["loc"] if p != "body"),"message":err["msg"]}
        for err in exc.errors()
    ]
    return JSONResponse(status_code=400,content=fail(400,"Invalid input",details))


@app.exception_handler(StarletteHTTPException)
async def http_handler(request:Request,exc:StarletteHTTPException):
    return JSONResponse(
        status_code=exc.status_code,
        content=fail(exc.status_code, str(exc.detail)),
        headers=getattr(exc, "headers", None),
    )


@app.exception_handler(Exception)
async def unhandled_handler(request: Request, exc: Exception):
    print(f"ERROR 500 on {request.method} {request.url.path}: {exc!r}")
    return JSONResponse(status_code=500,content=fail(500,"Internal server error"))



@app.middleware("http")
async def log_requests(request: Request, call_next):
    response=await call_next(request)
    client=request.client.host if request.client else "-"
    print(f"{client} {request.method} {request.url.path} -> {response.status_code}")
    return response


for router in (system.router, connections.router):
    app.include_router(router, prefix="/api/v1")


#for router in (system.router,auth.router,devices.router,admin.router,connections.router):
   # app.include_router(router, prefix="/api/v1")




