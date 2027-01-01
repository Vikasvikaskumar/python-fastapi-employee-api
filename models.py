
from sqlalchemy import Float, Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from database import Base


class Employee(Base):
    __tablename__ = "employees"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    name: Mapped[str] = mapped_column(String(100))
    age: Mapped[int] = mapped_column(Integer)
    salary: Mapped[float] = mapped_column(Float)
    city: Mapped[str] = mapped_column(String(100))
    # Nullable only to keep records created before email was introduced readable.
    email: Mapped[str | None] = mapped_column(String(254), nullable=True, unique=True)
