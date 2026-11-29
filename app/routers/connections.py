"""Netwarden extra:connection log.serveer.py reports evenets here"""
import hmac
from fastapi import APIRouter, Depends, Header, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session
from app.config import REPORTER_KEY
from app.database import get_db
from app.deps import get_current_user
from app.models import ConnectionEvent, Device, User
from app.responses import ok
from app.schemas import ConnectionIn


router=APIRouter(tags=["connections"])

def _event_out(e:ConnectionEvent) -> dict:
    return {
        "id":e.id,
        "device_id":e.device_id,
        "client_ip":e.client_ip,
        "client_port":e.client_port,
        "server_port":e.server_port,
        "verdict":e.verdict,
        "known":e.known,
        "created_at":e.created_at.isoformat(),
    }


@router.post("/connections",status_code=201)
def report_connection(
    body:ConnectionIn,
    x_reporter_key:str=Header(default=""),
    db:Session=Depends(get_db),
):
    #only server.py (which knows the key)may write eveents
    if not REPORTER_KEY or not hmac.compare_digest(x_reporter_key,REPORTER_KEY):
        raise HTTPException(status_code=401,detail="Invalid reporter key")
    #know device=its IP is registered(IP matching)
    device=db.scalars(select(Device).where(Device.ip_address == body.client_ip)).first()
    event = ConnectionEvent(
        device_id=device.id if device else None,
        client_ip=body.client_ip,
        client_port=body.client_port,
        server_port=body.server_port,
        verdict=body.verdict,
        known=device is not None,
    )
    db.add(event)
    db.commit()
    db.refresh(event)
    return ok(_event_out(event))



@router.get("/devices/{device_id}/connections")
def device_history(device_id: int,user: User=Depends(get_current_user),db:Session=Depends(get_db)):
    device=db.get(Device,device_id)
    if device is None:
        raise HTTPException(status_code=404,detail="Device not found")
    if device.owner_id != user.id and user.role != "admin":
        raise HTTPException(status_code=403,detail="Not your device")
    events = db.scalars(
        select(ConnectionEvent).where(ConnectionEvent.device_id == device_id)
        .order_by(ConnectionEvent.id.desc()).limit(100)
    )
    return ok([_event_out(e) for e in events])


@router.get("/alerts")
def alerts(_:User=Depends(get_current_user),db:Session=Depends(get_db)):
    """Unknown-device alerts(any logged-in user or unknown IPs belong to no owner)."""
    events = db.scalars(
        select(ConnectionEvent).where(ConnectionEvent.known.is_(False))
        .order_by(ConnectionEvent.id.desc()).limit(100)
    )
    return ok([_event_out(e) for e in events])