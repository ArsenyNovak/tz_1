from datetime import datetime, timezone

from sqlalchemy import select

from app.dao_base import BaseDAO
from app.database import async_session_maker
from app.models import Train


class TrainDAO(BaseDAO):
    model = Train

    @classmethod
    async def find_future_trains(cls):
        async with async_session_maker() as session:
            now = datetime.now(timezone.utc).replace(tzinfo=None)
            query = select(cls.model).filter(cls.model.swim_date > now)
            result = await session.execute(query)
            return result.scalars().all()