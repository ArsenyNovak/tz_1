from fastapi import HTTPException, status
from jose import jwt, JWTError
from datetime import datetime, timedelta, timezone

import bcrypt

from app.auth.dao import SwimmerDAO
from app.config import settings


def get_password_hash(password: str) -> str:
    return bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()


def verify_password(plain: str, hashed: str) -> bool:
    return bcrypt.checkpw(plain.encode(), hashed.encode())


def create_access_token(data: dict) -> str:
    to_encode = data.copy()
    expire = datetime.now(timezone.utc) + timedelta(minutes=30)
    to_encode.update({"exp": expire})
    encode_jwt = jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)
    return encode_jwt


def get_id_by_token(token:str):
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
    except JWTError:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail='Токен не валидный!')

    expire = payload.get('exp')
    expire_time = datetime.fromtimestamp(int(expire), tz=timezone.utc)
    if (not expire) or (expire_time < datetime.now(timezone.utc)):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail='Токен не валидный!')

    data_id = payload.get('sub')
    if not data_id:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail='Токен не валидный!')
    return data_id


async def get_current_user(token: str):
    swimmer_id = get_id_by_token(token=token)
    stored_swimmer = await SwimmerDAO.find_one_or_none_by_id(int(swimmer_id))
    if not stored_swimmer or stored_swimmer.is_active == False:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail='User not found')
    return stored_swimmer

