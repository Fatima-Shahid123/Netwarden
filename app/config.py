"""load settings from .env"""
import os
from dotenv import load_dotenv
load_dotenv()

def _required(name:str)->str:
    value=os.getenv(name)
    if not value or value=="CHANGE_ME":
       raise RuntimeError(
            f"Missing {name} in .env - copy .env.example to .env and fill it in "
            f"(python scripts/gen_keys.py generates the secrets)."
        )
    return value 

DATABASE_URL = _required("DATABASE_URL")
JWT_SECRET = _required("JWT_SECRET")
FERNET_KEY = _required("FERNET_KEY")
REPORTER_KEY = os.getenv("REPORTER_KEY", "")
SERVER_IP = os.getenv("SERVER_IP", "unknown")
COOKIE_SECURE = os.getenv("COOKIE_SECURE", "false").lower() == "true"
JWT_EXPIRE_MINUTES = int(os.getenv("JWT_EXPIRE_MINUTES", "20"))  # handout: 15-30 min
COOKIE_NAME = "token"