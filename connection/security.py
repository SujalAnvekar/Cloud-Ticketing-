import os
import jwt
from datetime import datetime,timedelta,timezone
from dotenv import load_dotenv
from pwdlib import PasswordHash


load_dotenv()
password_hash = PasswordHash.recommended()

# JWT configuration
SECRET_KEY=os.getenv("SECRET_KEY")

if not SECRET_KEY:
    raise RuntimeError("SECRET_KEY is missing from .env")


ALGORITHM="HS256"
ACCESS_TOKEN_EXPIRE_MINUTES=60*24

# Password Hashing 
def hash_password(password: str) -> str:
    return password_hash.hash(password)

# Password Verification
def verify_password(plain_password: str,hashed_password: str) -> bool:
    return password_hash.verify(plain_password,hashed_password)


# JWT Token 
def create_access_token(user_id,role:str|None) -> str:
    expire=datetime.now(timezone.utc)+timedelta(
        minutes=ACCESS_TOKEN_EXPIRE_MINUTES
    )

    payload={
        "sub":str(user_id),
        "role":role,
        "exp":expire
    }


    token=jwt.encode(
        payload,
        SECRET_KEY,
        algorithm=ALGORITHM
    )

    return token