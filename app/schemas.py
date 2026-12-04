import ipaddress
from typing import Literal,Optional
from pydantic import BaseModel,Field,field_validator

def checkEmail(em:str)->bool:
    if "@" not in em:
        return False
    if "." not in em:
        return False
    if " " in em:
        return False
    if em.startswith("@") or em.endswith("@"):
        return False
    if em.startswith(".") or em.endswith("."):
        return False
    return True

def checkMac(mc:str)->bool:
    mc=mc.replace("-",":")
    parts=mc.split(":")
    if len(parts)!=6:
        return False
    for item in parts:
        if len(item)!=2:
            return False
        for ch in item:
            if ch not in "0123456789abcdefABCDEF":
                return False
    return True

def strongPassword(val:str)->str :
    if len(val)<8:
        raise ValueError("password must be at least 8 characters")
    pwBytes=val.encode()
    if len(pwBytes)>72:
        raise ValueError("password must be at most 72 bytes")
    hasL=False
    hasD=False
    for ch in val:
        if ch.isalpha():
            hasL=True
        if ch.isdigit():
            hasD=True
    if hasL==False or hasD ==False:
        raise ValueError("passwrod must contain at least one letter and one digit")
    return val


class RegisterIn(BaseModel):
    email:str=Field(max_length=255)
    password:str
    @field_validator("email")
    @classmethod
    def check_email(cls,v:str)->str:
        v=v.strip().lower()
        if not checkEmail(v):
            raise ValueError("invalid email address")
        return v

    @field_validator("password")
    @classmethod
    def check_password(cls,v:str)->str:
        return strongPassword(v)


class LoginIn(BaseModel):
    email:str=Field(max_length=255)
    password:str=Field(max_length=200)


class ChangePasswordIn(BaseModel):
    old_password:str=Field(max_length=200)
    new_password:str

    @field_validator("new_password")
    @classmethod
    def check_password(cls,v:str)->str:
        return strongPassword(v)



class DeviceIn(BaseModel):
    name:str=Field(min_length=1,max_length=100)
    ip_address:str
    mac_address:str
    device_type:Optional[str]=Field(default=None,max_length=50)

    @field_validator("ip_address")
    @classmethod
    def check_ip(cls,v:str)->str:
        try:
            return str(ipaddress.ip_address(v.strip()))
        except ValueError:
            raise ValueError("invalid IP address")

    @field_validator("mac_address")
    @classmethod
    def check_mac(cls,v:str) -> str:
         v = v.strip()
         if not checkMac(v):
            raise ValueError("invalid MAC address (expected AA:BB:CC:DD:EE:FF)")
         return v.replace("-",":").upper()

class ConnectionIn(BaseModel):
    client_ip:str
    client_port:int=Field(ge=0,le=65535)
    server_port:int=Field(ge=0,le=65535)
    verdict:Literal["LOCAL","REMOTE"]
    @field_validator("client_ip")
    @classmethod
    def check_ip(cls,v:str)->str:
        try:
            return str(ipaddress.ip_address(v.strip()))
        except ValueError:
            raise ValueError("invalid IP address")
        
