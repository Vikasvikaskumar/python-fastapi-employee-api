from fastapi import Depends, FastAPI, HTTPException, status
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


class EmployeeUpdate(EmployeeCreate):
    """PUT requires the same complete set of fields as employee creation."""


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def employee_to_dict(employee: Employee) -> dict:
    """Convert an Employee ORM object to the API's employee JSON shape."""
    return {
        "id": employee.id,
        "name": employee.name,
        "age": employee.age,
        "salary": employee.salary,
        "city": employee.city,
    }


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


@app.post("/employees", status_code=status.HTTP_201_CREATED)
def create_employee(employee: EmployeeCreate, db: Session = Depends(get_db)):
    new_employee = Employee(
        name=employee.name,
        age=employee.age,
        salary=employee.salary,
        city=employee.city,
    )
    db.add(new_employee)
    try:
        db.commit()
    except Exception:
        db.rollback()
        raise
    db.refresh(new_employee)

    return {
        "message": "Employee created successfully",
        "employee": employee_to_dict(new_employee),
    }


@app.get("/employees")
def get_employees(db: Session = Depends(get_db)):
    employees = db.query(Employee).all()
    return {"employees": [employee_to_dict(employee) for employee in employees]}


@app.get("/employees/{employee_id}")
def get_employee(employee_id: int, db: Session = Depends(get_db)):
    employee = db.get(Employee, employee_id)
    if employee is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Employee with id {employee_id} was not found",
        )

    return {"employee": employee_to_dict(employee)}


@app.put("/employees/{employee_id}")
def update_employee(
    employee_id: int,
    employee_data: EmployeeUpdate,
    db: Session = Depends(get_db),
):
    employee = db.get(Employee, employee_id)
    if employee is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Employee with id {employee_id} was not found",
        )

    # PUT replaces the full employee resource, so all fields are required.
    employee.name = employee_data.name
    employee.age = employee_data.age
    employee.salary = employee_data.salary
    employee.city = employee_data.city

    try:
        db.commit()
    except Exception:
        db.rollback()
        raise
    db.refresh(employee)

    return {
        "message": "Employee updated successfully",
        "employee": employee_to_dict(employee),
    }


@app.delete("/employees/{employee_id}")
def delete_employee(employee_id: int, db: Session = Depends(get_db)):
    employee = db.get(Employee, employee_id)
    if employee is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Employee with id {employee_id} was not found",
        )

    try:
        db.delete(employee)
        db.commit()
    except Exception:
        db.rollback()
        raise

    return {"message": "Employee deleted successfully"}
