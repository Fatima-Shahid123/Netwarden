import os
from sqlalchemy import select
from app.database import Base, SessionLocal, engine
from app.models import User
from app.security import hash_password

em=os.getenv("ADMIN_EMAIL","").strip().lower()
pw=os.getenv("ADMIN_PASSWORD", "")
if not em or not pw or pw=="CHANGE_ME":
    raise SystemExit("Set ADMIN_EMAIL and ADMIN_PASSWORD in .env file first.")



Base.metadata.create_all(engine)
with SessionLocal() as db:
    usr=db.scalar(select(User).where(User.email==em))
    if usr:
        usr.role="admin"
        print(f"existing user {em} promoted to admin.")
    else:
        db.add(User(email=em,password_hash=hash_password(pw),role="admin"))
        print(f"Admin {em} created.")
    db.commit()
