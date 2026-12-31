
from sqlalchemy import Integer, String, Float
from sqlalchemy.orm import Mapped, mapped_column
from database import Base

class Employee(Base):

    __tablename__ = "employees"

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        index=True
    )

    name: Mapped[str] = mapped_column(String(100))

    age: Mapped[int] = mapped_column(Integer)

    salary: Mapped[float] = mapped_column(Float)

    city: Mapped[str] = mapped_column(String(100))
