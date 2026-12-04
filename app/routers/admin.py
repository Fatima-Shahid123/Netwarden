from fastapi import APIRouter, Depends
from sqlalchemy import func, select
from sqlalchemy.orm import Session
from app.database import get_db
from app.deps import require_admin
from app.models import ConnectionEvent, Device, User
from app.responses import ok

router=APIRouter(prefix="/admin",tags=["admin"])

@router.get("/stats")
def stats(_:User=Depends(require_admin),db:Session=Depends(get_db)):
    return ok({
        "users":db.scalar(select(func.count(User.id))),
        "devices":db.scalar(select(func.count(Device.id))),
        "connection_events":db.scalar(select(func.count(ConnectionEvent.id))),
        "unknown_connections":db.scalar(
            select(func.count(ConnectionEvent.id)).where(ConnectionEvent.known.is_(False))
        ),
    })
