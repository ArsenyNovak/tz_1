from datetime import datetime, timezone
from typing import Dict, Any

from sqlalchemy import select, update
from sqlalchemy.orm import selectinload, with_loader_criteria

from app.dao_base import BaseDAO
from app.database import async_session_maker
from app.models import Swimmer, SwimmerTrain, Train



class SwimmerDAO(BaseDAO):
    model = Swimmer

    @classmethod
    async def update_by_id(cls, data_id: int, update_values: Dict[str, Any]):
        async with async_session_maker() as session:
            query = (
                update(cls.model)
                .where(cls.model.id == data_id)
                .values(**update_values)
            )
            await session.execute(query)
            await session.commit()


    @classmethod
    async def add_my_train(cls, swimmer_id: int, train_id: int):

        async with async_session_maker() as session:
            swimmer = await session.get(Swimmer, swimmer_id)
            if not swimmer or not swimmer.is_active:
                return False

            train = await session.get(Train, train_id)
            if not train or train.access_place <=0:
                return False

            if await session.get(SwimmerTrain, (swimmer_id, train_id)):
                return False

            train.access_place -= 1

            relation = SwimmerTrain(swimmer_id=swimmer_id, train_id=train_id)
            session.add(relation)

            await session.commit()
            await session.refresh(train)

            return True

    @classmethod
    async def find_all_my_train(cls, **filter_by):

        async with async_session_maker() as session:
            now = datetime.now(timezone.utc).replace(tzinfo=None)  # текущее время

            query = (
                select(cls.model)
                .filter_by(**filter_by)
                .options(
                    selectinload(cls.model.trains),
                    with_loader_criteria(
                        cls.model.trains,
                        Train.swim_date > now)

                )
            )

            result = await session.execute(query)
            return result.scalars().all()

    @classmethod
    async def remove_train(cls, swimmer_id: int, train_id: int):

        async with async_session_maker() as session:
            relation = await session.get(SwimmerTrain, (swimmer_id, train_id))
            if not relation:
                return False
            await session.delete(relation)

            train = await session.get(Train, train_id)
            train.access_place += 1

            await session.commit()
            return True