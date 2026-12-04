import jwt
from fastapi import Depends, HTTPException, Request
from sqlalchemy.orm import Session
from app.config import COOKIE_NAME
from app.database import get_db
from app.models import User
from app.security import decode_token

def get_current_user(req:Request,db:Session=Depends(get_db))->User:
    tok=req.cookies.get(COOKIE_NAME)
    if not tok:
        raise HTTPException(status_code=401,detail="Not authenticated")
    try:
        claims=decode_token(tok)
        uid=int(claims["sub"])
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401,detail="Token expired")
    except (jwt.PyJWTError,KeyError,ValueError):
        raise HTTPException(status_code=401,detail="Invalid token")
    usr=db.get(User,uid)
    if usr is None:
        raise HTTPException(status_code=401,detail="User no longer exists")
    return usr

def require_admin(usr:User=Depends(get_current_user))->User:
    if usr.role!="admin":
        raise HTTPException(status_code=403,detail="Admin access required")
    return usr
