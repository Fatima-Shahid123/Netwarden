from fastapi import APIRouter, Depends, HTTPException, Response
from sqlalchemy import select
from sqlalchemy.orm import Session
from app.config import COOKIE_NAME,COOKIE_SECURE,JWT_EXPIRE_MINUTES
from app.database import get_db
from app.deps import get_current_user
from app.models import User
from app.responses import ok
from app.schemas import ChangePasswordIn,LoginIn,RegisterIn
from app.security import create_token,fake_verify,hash_password,verify_password

router=APIRouter(prefix="/auth",tags=["auth"])

def _set_cookie(resp:Response,usr:User)->None:
    resp.set_cookie(
        COOKIE_NAME,
        create_token(usr.id,usr.role),
        httponly=True,
        secure=COOKIE_SECURE,
        samesite="strict",
        max_age=JWT_EXPIRE_MINUTES * 60,
    )

def _user_out(usr:User)->dict:
    return{"id":usr.id,"email":usr.email,"role":usr.role}

@router.post("/register",status_code=201)
def register(body:RegisterIn,db:Session=Depends(get_db)):
    if db.scalar(select(User).where(User.email==body.email)):
        raise HTTPException(status_code=400,detail="Email already registered")
    usr=User(email=body.email,password_hash=hash_password(body.password),role="user")
    db.add(usr)
    db.commit()
    db.refresh(usr)
    return ok(_user_out(usr))



@router.post("/login")
def login(body:LoginIn,response:Response,db:Session=Depends(get_db)):
    usr=db.scalar(select(User).where(User.email==body.email.strip().lower()))
    if usr is None:
        fake_verify(body.password)
        raise HTTPException(status_code=401,detail="Invalid email or password")
    if not verify_password(body.password,usr.password_hash):
        raise HTTPException(status_code=401,detail="Invalid email or password")
    _set_cookie(response,usr)
    return ok(_user_out(usr))


@router.post("/logout")
def logout(response: Response):
    response.delete_cookie(COOKIE_NAME,httponly=True,secure=COOKIE_SECURE,samesite="strict")
    return ok({"message":"Logged out"})




@router.post("/change-password")
def change_password(
    body:ChangePasswordIn,
    response:Response,
    user:User=Depends(get_current_user),
    db:Session=Depends(get_db),
):
    if not verify_password(body.old_password,user.password_hash):
        raise HTTPException(status_code=400,detail="Old password is incorrect")
    user.password_hash=hash_password(body.new_password)
    db.commit()
    _set_cookie(response,user)
    return ok({"message":"Password changed"})



@router.get("/me")
def me(user:User=Depends(get_current_user)):
    return ok(_user_out(user))
