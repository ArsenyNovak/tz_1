from datetime import datetime

from sqlalchemy import func, text, String, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class Swimmer(Base):
    __tablename__ = 'swimmers'

    id: Mapped[int] = mapped_column(primary_key=True)
    first_name: Mapped[str]
    last_name: Mapped[str]
    email: Mapped[str] = mapped_column(unique=True, nullable=False)
    password: Mapped[str] = mapped_column(String, nullable=False)
    created_at: Mapped[datetime] = mapped_column(server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(server_default=func.now(),
                                                       onupdate=datetime.now)
    trains: Mapped[list["Train"]] = relationship("Train",
                                                     secondary="swimmers_train",
                                                     back_populates="swimmers")
    is_active: Mapped[bool] = mapped_column(default=True, server_default=text('True'), nullable=False)
    is_admin: Mapped[bool] = mapped_column(default=False, server_default=text('false'), nullable=False)


class Train(Base):
    __tablename__ = "trains"

    id: Mapped[int] = mapped_column(primary_key=True)
    swim_date: Mapped[datetime]
    access_place: Mapped[int]
    swimmers: Mapped[list["Swimmer"]] = relationship("Swimmer",
                                                     secondary="swimmers_train",
                                                     back_populates="trains")
    created_at: Mapped[datetime] = mapped_column(server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(server_default=func.now(),
                                                 onupdate=datetime.now)

class SwimmerTrain(Base):
    __tablename__ = "swimmers_train"

    swimmer_id: Mapped[int] = mapped_column(ForeignKey("swimmers.id"), primary_key=True)
    train_id: Mapped[int] = mapped_column(ForeignKey("trains.id"), primary_key=True)