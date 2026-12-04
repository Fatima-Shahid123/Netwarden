from datetime import datetime, timedelta, timezone
import bcrypt
import jwt
from cryptography.fernet import Fernet
from app.config import FERNET_KEY, JWT_EXPIRE_MINUTES, JWT_SECRET

crypt=Fernet(FERNET_KEY.encode())
#used to burn the same time when a login email does not exists...
dummyHash=bcrypt.hashpw(b"dummy-password",bcrypt.gensalt()).decode()

def hash_password(pw:str)->str:
    return bcrypt.hashpw(pw.encode(),bcrypt.gensalt()).decode()

def verify_password(pw:str,pwHash:str)->bool:
    try:
        return bcrypt.checkpw(pw.encode()[:72],pwHash.encode())
    except ValueError:
        return False


def fake_verify(pw:str)->None:
    verify_password(pw,dummyHash)

def create_token(uid:int,rl:str)->str:
    ts=datetime.now(timezone.utc)
    claims={
        "sub":str(uid),
        "role":rl,
        "iat":ts,
        "exp":ts+timedelta(minutes=JWT_EXPIRE_MINUTES),
    }
    return jwt.encode(claims,JWT_SECRET,algorithm="HS256")



def decode_token(tok:str)->dict:
    return jwt.decode(tok,JWT_SECRET,algorithms=["HS256"])

def encrypt_text(txt:str)->str:
    return crypt.encrypt(txt.encode()).decode()


def decrypt_text(tok:str)->str:
    return crypt.decrypt(tok.encode()).decode()
