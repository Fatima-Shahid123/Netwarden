from datetime import datetime,timezone
from typing import Optional

from sqlalchemy import Boolean,DateTime,ForeignKey,Integer,String,Text
from sqlalchemy.orm import Mapped,mapped_column

from app.database import Base

def _now()->datetime:
    return datetime.now(timezone.utc)


class User(Base):
    __tablename__="users"

    id:Mapped[int]=mapped_column(primary_key=True)
    email:Mapped[str]=mapped_column(String(255),unique=True,index=True)
    password_hash:Mapped[str]=mapped_column(String(255))
    role:Mapped[str]=mapped_column(String(10),default="user")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_now)



class Device(Base):
    __tablename__="devices"

    id:Mapped[int]=mapped_column(primary_key=True)
    owner_id:Mapped[int]=mapped_column(ForeignKey("users.id",ondelete="CASCADE"),index=True)
    name:Mapped[str]=mapped_column(String(100))
    ip_address:Mapped[str]=mapped_column(String(45),index=True)
    device_type:Mapped[Optional[str]]=mapped_column(String(50),nullable=True)
    mac_encrypted:Mapped[str]=mapped_column(Text)  
    created_at:Mapped[datetime]=mapped_column(DateTime(timezone=True),default=_now)


class ConnectionEvent(Base):
    __tablename__ ="connection_events"

    id: Mapped[int]=mapped_column(primary_key=True)
    device_id:Mapped[Optional[int]]=mapped_column(
        ForeignKey("devices.id",ondelete="SET NULL"),nullable=True,index=True
    )
    client_ip:Mapped[str]=mapped_column(String(45))
    client_port:Mapped[int]=mapped_column(Integer)
    server_port:Mapped[int]=mapped_column(Integer)
    verdict:Mapped[str]=mapped_column(String(10))  
    known:Mapped[bool]=mapped_column(Boolean,default=False)
    created_at:Mapped[datetime]=mapped_column(DateTime(timezone=True),default=_now)



    