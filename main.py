from fastapi import Depends, FastAPI
from pydantic import BaseModel
from sqlalchemy.orm import Session

from database import Base, SessionLocal, engine
from models import Employee


app = FastAPI()

# Import models before creating tables so SQLAlchemy knows their definitions.
Base.metadata.create_all(bind=engine)


class EmployeeCreate(BaseModel):
    name: str
    age: int
    salary: float
    city: str


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@app.get("/")
def home():
    return {
        "message": "Welcome to Python Backend Development",
        "developer": "Vikas devople crate API",
    }


@app.get("/about")
def about():
    return {"language": "Python", "framework": "FastAPI"}


@app.get("/skills")
def skills():
    return {"skills": ["PHP", "Python", "MySQL", "CodeIgniter 4"]}


@app.post("/employees")
def create_employee(employee: EmployeeCreate, db: Session = Depends(get_db)):
    new_employee = Employee(
        name=employee.name,
        age=employee.age,
        salary=employee.salary,
        city=employee.city,
    )
    db.add(new_employee)
    db.commit()
    db.refresh(new_employee)

    return {
        "message": "Employee created successfully",
        "employee": {
            "id": new_employee.id,
            "name": new_employee.name,
            "age": new_employee.age,
            "salary": new_employee.salary,
            "city": new_employee.city,
        },
    }


@app.get("/employees")
def get_employees(db: Session = Depends(get_db)):
    employees = db.query(Employee).all()
    return {
        "employees": [
            {
                "id": employee.id,
                "name": employee.name,
                "age": employee.age,
                "salary": employee.salary,
                "city": employee.city,
            }
            for employee in employees
        ]
    }
