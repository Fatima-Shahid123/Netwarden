from fastapi import APIRouter, Depends,HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session
from app.database import get_db
from app.deps import get_current_user
from app.models import Device,User
from app.responses import ok
from app.schemas import DeviceIn
from app.security import decrypt_text,encrypt_text


router=APIRouter(prefix="/devices",tags=["devices"])


def _out(dev:Device)->dict:
    return{
        "id":dev.id,
        "owner_id":dev.owner_id,
        "name":dev.name,
        "ip_address":dev.ip_address,
        "device_type":dev.device_type,
        "mac_address":decrypt_text(dev.mac_encrypted),
        "created_at":dev.created_at.isoformat(),
    }


def _get_allowed(did:int,usr:User,db:Session)->Device:
    dev=db.get(Device,did)
    if dev is None:
        raise HTTPException(status_code=404,detail="Device not found")
    if dev.owner_id!=usr.id and usr.role!="admin":
        raise HTTPException(status_code=403,detail="Not your device")
    return dev



@router.post("",status_code=201)

def create_device(body:DeviceIn,user:User=Depends(get_current_user),db:Session=Depends(get_db)):
    dev=Device(
         owner_id=user.id,
        name=body.name,
        ip_address=body.ip_address,
        device_type=body.device_type,
        mac_encrypted=encrypt_text(body.mac_address),
    )
    db.add(dev)
    db.commit()
    db.refresh(dev)
    return ok(_out(dev))



@router.get("")
def list_devices(user:User=Depends(get_current_user),db:Session=Depends(get_db)):
    qry=select(Device).order_by(Device.id)
    if user.role!="admin":
        qry=qry.where(Device.owner_id==user.id)
    return ok([_out(dev) for dev in db.scalars(qry)])




@router.get("/{device_id}")
def get_device(device_id:int,user:User=Depends(get_current_user),db:Session=Depends(get_db)):
    return ok(_out(_get_allowed(device_id,user,db)))


@router.put("/{device_id}")
def update_device(device_id:int,body:DeviceIn,user:User=Depends(get_current_user),db:Session=Depends(get_db)):
    dev=_get_allowed(device_id, user, db)
    dev.name=body.name
    dev.ip_address=body.ip_address
    dev.device_type=body.device_type
    dev.mac_encrypted=encrypt_text(body.mac_address)
    db.commit()
    db.refresh(dev)
    return ok(_out(dev))





@router.delete("/{device_id}")
def delete_device(device_id:int,user:User=Depends(get_current_user),db:Session=Depends(get_db)):
    dev=_get_allowed(device_id,user,db)
    db.delete(dev)
    db.commit()
    return ok({"message":"Device deleted"})
