from passlib.context import CryptContext

from jose import jwt

from datetime import datetime, timedelta, timezone

from fastapi.security import OAuth2PasswordBearer
from fastapi import Depends, HTTPException

from sqlalchemy.orm import Session
from sqlalchemy import select

from models import User
from database import get_db

SECRET_KEY = "zes54e6r76t8yiugyvhg34e56r7869uihjvbjhuo5@#$RFçƒ†¥¨¨øπ¬"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60
oauth2_scheme = OAuth2PasswordBearer(tokenUrl='/login')
# What does oauth2_scheme do? It is a callable object that can be used with Depends() to extract the token from the Authorization header of incoming requests. 
# It will return the token as a string, which can then be used to decode and verify the JWT.
# The authorization header is expected to be in the format "Bearer <token>", where <token> is the JWT. 
# The tokenUrl parameter specifies the URL where clients can obtain a token, which in this case is the /login endpoint.

pwd_context = CryptContext(
    schemes=["bcrypt"],
    deprecated="auto"
)

def hash_password(password: str):
    return pwd_context.hash(password)

def verify_password(plain_password: str, hashed_password: str):
    return pwd_context.verify(
        plain_password,
        hashed_password
    )

def create_access_token(user_id):
    expire = datetime.now(timezone.utc) + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES) # timedelta is just adding time

    payload = {
        "sub": user_id,
        "exp": expire
    }

    token = jwt.encode(
        payload,
        SECRET_KEY,
        algorithm=ALGORITHM
    )

    return token


def get_current_user(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)):
    #oauth2_scheme is a callable object which is why we can use it with Depends()
    try:
        payload = jwt.decode(
            token,
            SECRET_KEY,
            algorithms=[ALGORITHM]
        )
    except jwt.JWTError:
        raise HTTPException(status_code=401, detail="Invalid token")
    
    # try except block as opposed to if else because if the token is valid but the user doesn't exist, we want to return a 401 error instead of a 500 error.

    user_id = payload['sub']

    current_user = db.execute(select(User).where(User.id == user_id)).scalar_one_or_none()

    if not current_user:
        raise HTTPException(status_code=401, detail="Invalid user")
    
    return current_user