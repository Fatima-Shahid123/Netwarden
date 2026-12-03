import os
from sqlalchemy import select
from app.database import Base, SessionLocal, engine
from app.models import User
from app.security import hash_password

email=os.getenv("ADMIN_EMAIL","").strip().lower()
password=os.getenv("ADMIN_PASSWORD", "")
if not email or not password or password=="CHANGE_ME":
    raise SystemExit("Set ADMIN_EMAIL and ADMIN_PASSWORD in .env first.")



Base.metadata.create_all(engine)
with SessionLocal() as db:
    user=db.scalar(select(User).where(User.email==email))
    if user:
        user.role="admin"
        print(f"Existing user {email} promoted to admin.")
    else:
        db.add(User(email=email,password_hash=hash_password(password),role="admin"))
        print(f"Admin {email} created.")
    db.commit()
