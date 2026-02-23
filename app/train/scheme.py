from datetime import datetime

from pydantic import BaseModel, ConfigDict


class TrainCreate(BaseModel):

    swim_date: datetime
    access_place: int

    model_config = ConfigDict(from_attributes=True)


class AddTrainToSwimmer(BaseModel):

    id: int


class TrainResponse(BaseModel):

    id: int
    swim_date: datetime

    model_config = ConfigDict(from_attributes=True)
