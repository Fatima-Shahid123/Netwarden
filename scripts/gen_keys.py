import secrets
from cryptography.fernet import Fernet

print("JWT_SECRET="+secrets.token_urlsafe(48))
print("FERNET_KEY="+Fernet.generate_key().decode())
print("REPORTER_KEY="+secrets.token_urlsafe(32))