from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status

from app.auth.dao import SwimmerDAO
from app.auth.router import apikey_scheme
from app.auth.utils import get_current_user, get_id_by_token
from app.train.dao import TrainDAO
from app.train.scheme import TrainCreate, AddTrainToSwimmer, TrainResponse

router = APIRouter(prefix='/train', tags=['Работа c тренировками'])



@router.post("/add/")
async def add_train(access_token: Annotated[str, Depends(apikey_scheme)], data: TrainCreate):
    stored_swimmer = await get_current_user(token=access_token)
    if not stored_swimmer.is_admin:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail='Forbidden')
    await TrainDAO.add(swim_date=data.swim_date.replace(tzinfo=None), access_place=data.access_place)
    return {'message': 'Тренировка успешно добавлена'}


@router.get("/list/")
async def list_train():
    trains = await TrainDAO.find_future_trains()
    return [TrainCreate.model_validate(train) for train in trains]


@router.post("/add_my_train/")
async def add_train_to_swimmer(access_token: Annotated[str, Depends(apikey_scheme)], data: AddTrainToSwimmer) -> dict:
    swimmer_id = get_id_by_token(token=access_token)
    success = await SwimmerDAO.add_my_train(int(swimmer_id), data.id)
    if not success:
        raise HTTPException(
            status_code=400,
            detail="Не удалось добавить: нет мест или пловец уже записан"
        )
    return {"message": "Вы записались на тренировку"}


@router.get("/list_my_train/")
async def list_my_train(access_token: Annotated[str, Depends(apikey_scheme)]):
    swimmer_id = get_id_by_token(token=access_token)
    stored_swimmer = await SwimmerDAO.find_all_my_train(id=int(swimmer_id))
    return [TrainResponse.model_validate(train) for train in stored_swimmer[0].trains]


@router.delete("/delete_my_train/")
async def delete_my_train(access_token: Annotated[str, Depends(apikey_scheme)], train_id: int) -> dict:
    swimmer_id = get_id_by_token(token=access_token)
    success = await SwimmerDAO.remove_train(int(swimmer_id), train_id)
    if not success:
        raise HTTPException(status_code=404, detail="Тренировка не найдена")
    return {"message": "Вы отменили тренировку"}

