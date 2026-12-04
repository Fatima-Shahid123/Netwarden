import socket
from fastapi import APIRouter,Depends,Request
from sqlalchemy import text
from sqlalchemy.orm import Session
from app.config import SERVER_IP
from app.database import get_db
from app.responses import ok

router=APIRouter()

@router.get("/health")
def health(db:Session=Depends(get_db)):
    try:
        db.execute(text("Select 1"))
        database=True
    except Exception:
        database=False
    return ok({
        "hostname":socket.gethostname(),
        "ip":SERVER_IP, 
        "database":database,
    })

@router.get("/whoami")
def whoami(request:Request):
    client_ip=request.client.host if request.client else "unknown"
    #this connection arrived on=the servers's IP for this client
    server=request.scope.get("server") or ("unknown",0)
    server_ip=server[0]
    is_local=client_ip in ("127.0.0.1","::1") or client_ip == server_ip
    return ok({
        "client_ip":client_ip,
        "client_port":request.client.port if request.client else None,
        "server_ip":server_ip,
        "server_port":server[1],
        "verdict":"LOCAL" if is_local else "REMOTE",
       #empty now;becomes important once Nginx in front
        "x_forwarded_for":request.headers.get("x-forwarded-for"),
    })
