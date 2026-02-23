from typing import Annotated

from fastapi import APIRouter, HTTPException, status, Depends
from fastapi.security import APIKeyHeader

from app.auth.dao import SwimmerDAO
from app.auth.scheme import SwimmerRegistration, SwimmerLogin, SwimmerORM, SwimmerUpdate
from app.auth.utils import get_password_hash, verify_password, create_access_token, get_current_user

router = APIRouter(prefix='/auth', tags=['Работа c профилем (авторизация)'])
apikey_scheme = APIKeyHeader(name='Authorization')


@router.post("/register/")
async def register_swimmer(data: SwimmerRegistration) -> dict:
    stored_swimmer = await SwimmerDAO.find_one_or_none(email=data.email)
    if stored_swimmer and stored_swimmer.is_active == True:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail='Пользователь уже существует'
        )
    password = get_password_hash(data.password)
    is_admin = data.email == "arsenya@mail.ru"
    if stored_swimmer and stored_swimmer.is_active == False:
        update_data = data.model_dump(exclude_unset=True)
        update_data["password"] = password
        update_data["is_active"] = True
        update_data["is_admin"] = is_admin
        await SwimmerDAO.update_by_id(stored_swimmer.id, update_data)
        return {'message': 'Мы рады видеть вас снова!'}

    await SwimmerDAO.add(first_name=data.first_name, last_name=data.last_name,
                         email=data.email, password=password, is_admin=is_admin)
    return {'message': 'Вы успешно зарегистрированы!'}


@router.post("/login/")
async def login_swimmer(data: SwimmerLogin)-> dict:
    stored_swimmer = await SwimmerDAO.find_one_or_none(email=data.email, is_active=True)
    if not stored_swimmer or verify_password(plain=data.password, hashed=stored_swimmer.password) is False:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED,
                            detail='Неверная почта или пароль')
    access_token = create_access_token({"sub": str(stored_swimmer.id)})
    return {'access_token': access_token}


@router.get("/profile/")
async def profile(access_token: Annotated[str, Depends(apikey_scheme)]) -> SwimmerORM:
    stored_swimmer = await get_current_user(token=access_token)
    return SwimmerORM.model_validate(stored_swimmer)


@router.patch("/profile/")
async def update_profile(access_token: Annotated[str, Depends(apikey_scheme)], data: SwimmerUpdate)-> dict:
    stored_swimmer = await get_current_user(token=access_token)
    update_data = data.model_dump(exclude_unset=True)
    if not update_data:
        raise HTTPException(status_code=400, detail='Нет данных для обновления')
    await SwimmerDAO.update_by_id(stored_swimmer.id, update_data)
    return {'message': 'Профиль успешно обновлён'}


@router.delete("/logout/")
async def delete_profile(access_token: Annotated[str, Depends(apikey_scheme)]) -> dict:
    stored_swimmer = await get_current_user(token=access_token)
    await SwimmerDAO.update_by_id(stored_swimmer.id, {"is_active": False})
    return {"message": "Профиль успешно удалён"}
