from typing import Literal

from fastapi import Depends, FastAPI, HTTPException, Query, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from sqlalchemy import or_
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session, joinedload

from database import Base, SessionLocal, engine
from models import Department, Employee
from schemas import (
    DepartmentCreate,
    DepartmentEnvelope,
    DepartmentListResponse,
    DepartmentMessageResponse,
    DepartmentUpdate,
    EmployeeCreate,
    EmployeeEnvelope,
    EmployeeMessageResponse,
    EmployeePaginatedResponse,
    EmployeeUpdate,
    MessageResponse,
)


app = FastAPI()

# Import models before creating tables so SQLAlchemy knows their definitions.
Base.metadata.create_all(bind=engine)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@app.exception_handler(RequestValidationError)
async def request_validation_error_handler(
    _request: Request,
    exc: RequestValidationError,
):
    """Return a stable, readable 422 response without echoing input values."""
    errors = [
        {
            "field": ".".join(str(part) for part in error["loc"]),
            "message": error["msg"],
            "type": error["type"],
        }
        for error in exc.errors()
    ]
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content={"message": "Request validation failed", "errors": errors},
    )


def ensure_email_available(db: Session, email: str, employee_id: int | None = None):
    """Reject duplicate email addresses with an HTTP 409 response."""
    existing_employee = db.query(Employee).filter(Employee.email == email).first()
    if existing_employee is not None and existing_employee.id != employee_id:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="An employee with this email already exists",
        )


def get_department_or_404(
    db: Session,
    department_id: int | None,
) -> Department | None:
    """Return the requested department, or None when no department was given."""
    if department_id is None:
        return None

    department = db.get(Department, department_id)
    if department is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Department with id {department_id} was not found",
        )
    return department


def commit_employee_changes(db: Session) -> None:
    """Commit employee writes and translate a unique-email race to HTTP 409."""
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="An employee with this email already exists",
        ) from exc
    except Exception:
        db.rollback()
        raise


def ensure_department_name_available(
    db: Session,
    name: str,
    department_id: int | None = None,
) -> None:
    """Reject duplicate department names with an HTTP 409 response."""
    existing_department = (
        db.query(Department).filter(Department.name == name).first()
    )
    if existing_department is not None and existing_department.id != department_id:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="A department with this name already exists",
        )


def commit_department_changes(db: Session) -> None:
    """Commit department writes and translate duplicate names to HTTP 409."""
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="A department with this name already exists",
        ) from exc
    except Exception:
        db.rollback()
        raise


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


@app.post(
    "/employees",
    status_code=status.HTTP_201_CREATED,
    response_model=EmployeeMessageResponse,
)
def create_employee(employee: EmployeeCreate, db: Session = Depends(get_db)):
    department = get_department_or_404(db, employee.department_id)
    ensure_email_available(db, str(employee.email))
    new_employee = Employee(
        name=employee.name,
        age=employee.age,
        salary=employee.salary,
        email=str(employee.email),
        city=employee.city,
        department=department,
    )
    db.add(new_employee)
    commit_employee_changes(db)
    db.refresh(new_employee)

    return {
        "message": "Employee created successfully",
        "employee": new_employee,
    }


@app.get("/employees", response_model=EmployeePaginatedResponse)
def get_employees(
    search: str | None = Query(default=None, min_length=1, max_length=254),
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=10, ge=1, le=100),
    department_id: int | None = Query(default=None, ge=1),
    min_salary: float | None = Query(
        default=None,
        ge=0,
        allow_inf_nan=False,
    ),
    max_salary: float | None = Query(
        default=None,
        ge=0,
        allow_inf_nan=False,
    ),
    name: str | None = Query(default=None, min_length=1, max_length=100),
    city: str | None = Query(default=None, min_length=1, max_length=100),
    sort_by: Literal["id", "name", "age", "salary"] = Query(default="id"),
    sort_order: Literal["asc", "desc"] = Query(default="asc"),
    db: Session = Depends(get_db),
):
    employee_query = db.query(Employee).options(joinedload(Employee.department))

    if (
        min_salary is not None
        and max_salary is not None
        and min_salary > max_salary
    ):
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="min_salary cannot be greater than max_salary",
        )

    # General search checks name, email, and city with a case-insensitive match.
    search_filter = search.strip() if search is not None else None
    if search_filter:
        search_pattern = f"%{search_filter}%"
        employee_query = employee_query.filter(
            or_(
                Employee.name.ilike(search_pattern),
                Employee.email.ilike(search_pattern),
                Employee.city.ilike(search_pattern),
            )
        )

    # Dedicated name and city filters can narrow the general search results.
    name_filter = name.strip() if name is not None else None
    city_filter = city.strip() if city is not None else None
    if name_filter:
        employee_query = employee_query.filter(
            Employee.name.ilike(f"%{name_filter}%")
        )
    if city_filter:
        employee_query = employee_query.filter(Employee.city.ilike(city_filter))
    if department_id is not None:
        employee_query = employee_query.filter(
            Employee.department_id == department_id
        )
    if min_salary is not None:
        employee_query = employee_query.filter(Employee.salary >= min_salary)
    if max_salary is not None:
        employee_query = employee_query.filter(Employee.salary <= max_salary)

    total = employee_query.count()
    sort_columns = {
        "id": Employee.id,
        "name": Employee.name,
        "age": Employee.age,
        "salary": Employee.salary,
    }
    sort_column = sort_columns[sort_by]
    sort_expression = (
        sort_column.desc() if sort_order == "desc" else sort_column.asc()
    )
    order_by = [sort_expression]
    if sort_by != "id":
        # Keep page boundaries stable when multiple rows share a sort value.
        order_by.append(Employee.id.asc())

    employees = (
        employee_query.order_by(*order_by).offset(skip).limit(limit).all()
    )
    current_page = skip // limit + 1
    total_pages = (total + limit - 1) // limit
    return {
        "employees": employees,
        "total": total,
        "current_page": current_page,
        "total_pages": total_pages,
        "skip": skip,
        "limit": limit,
    }


@app.get("/employees/{employee_id}", response_model=EmployeeEnvelope)
def get_employee(employee_id: int, db: Session = Depends(get_db)):
    employee = (
        db.query(Employee)
        .options(joinedload(Employee.department))
        .filter(Employee.id == employee_id)
        .first()
    )
    if employee is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Employee with id {employee_id} was not found",
        )

    return {"employee": employee}


@app.put("/employees/{employee_id}", response_model=EmployeeMessageResponse)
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

    department = get_department_or_404(db, employee_data.department_id)
    ensure_email_available(db, str(employee_data.email), employee_id=employee_id)

    # PUT replaces the full employee resource, so all fields are required.
    employee.name = employee_data.name
    employee.age = employee_data.age
    employee.salary = employee_data.salary
    employee.email = str(employee_data.email)
    employee.city = employee_data.city
    employee.department = department

    commit_employee_changes(db)
    db.refresh(employee)

    return {
        "message": "Employee updated successfully",
        "employee": employee,
    }


@app.delete("/employees/{employee_id}", response_model=MessageResponse)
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


@app.post(
    "/departments",
    status_code=status.HTTP_201_CREATED,
    response_model=DepartmentMessageResponse,
)
def create_department(
    department_data: DepartmentCreate,
    db: Session = Depends(get_db),
):
    ensure_department_name_available(db, department_data.name)
    department = Department(
        name=department_data.name,
        description=department_data.description,
    )
    db.add(department)
    commit_department_changes(db)
    db.refresh(department)

    return {
        "message": "Department created successfully",
        "department": department,
    }


@app.get("/departments", response_model=DepartmentListResponse)
def get_departments(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=10, ge=1, le=100),
    search: str | None = Query(default=None, min_length=1, max_length=255),
    sort_by: Literal["id", "name", "created_at"] = Query(default="id"),
    sort_order: Literal["asc", "desc"] = Query(default="asc"),
    db: Session = Depends(get_db),
):
    department_query = db.query(Department)

    search_filter = search.strip() if search is not None else None
    if search_filter:
        search_pattern = f"%{search_filter}%"
        department_query = department_query.filter(
            or_(
                Department.name.ilike(search_pattern),
                Department.description.ilike(search_pattern),
            )
        )

    total = department_query.count()
    sort_columns = {
        "id": Department.id,
        "name": Department.name,
        "created_at": Department.created_at,
    }
    sort_column = sort_columns[sort_by]
    sort_expression = (
        sort_column.desc() if sort_order == "desc" else sort_column.asc()
    )
    order_by = [sort_expression]
    if sort_by != "id":
        order_by.append(Department.id.asc())

    departments = (
        department_query.order_by(*order_by).offset(skip).limit(limit).all()
    )
    current_page = skip // limit + 1
    total_pages = (total + limit - 1) // limit
    return {
        "departments": departments,
        "total": total,
        "current_page": current_page,
        "total_pages": total_pages,
        "skip": skip,
        "limit": limit,
    }


@app.get("/departments/{department_id}", response_model=DepartmentEnvelope)
def get_department(department_id: int, db: Session = Depends(get_db)):
    department = db.get(Department, department_id)
    if department is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Department with id {department_id} was not found",
        )

    return {"department": department}


@app.get(
    "/departments/{department_id}/employees",
    response_model=EmployeePaginatedResponse,
)
def get_department_employees(
    department_id: int,
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=10, ge=1, le=100),
    db: Session = Depends(get_db),
):
    get_department_or_404(db, department_id)
    employee_query = (
        db.query(Employee)
        .options(joinedload(Employee.department))
        .filter(Employee.department_id == department_id)
    )
    total = employee_query.count()
    employees = (
        employee_query.order_by(Employee.id).offset(skip).limit(limit).all()
    )
    current_page = skip // limit + 1
    total_pages = (total + limit - 1) // limit
    return {
        "employees": employees,
        "total": total,
        "current_page": current_page,
        "total_pages": total_pages,
        "skip": skip,
        "limit": limit,
    }


@app.put(
    "/departments/{department_id}",
    response_model=DepartmentMessageResponse,
)
def update_department(
    department_id: int,
    department_data: DepartmentUpdate,
    db: Session = Depends(get_db),
):
    department = db.get(Department, department_id)
    if department is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Department with id {department_id} was not found",
        )

    ensure_department_name_available(
        db,
        department_data.name,
        department_id=department_id,
    )
    department.name = department_data.name
    department.description = department_data.description
    commit_department_changes(db)
    db.refresh(department)

    return {
        "message": "Department updated successfully",
        "department": department,
    }


@app.delete("/departments/{department_id}", response_model=MessageResponse)
def delete_department(department_id: int, db: Session = Depends(get_db)):
    department = db.get(Department, department_id)
    if department is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Department with id {department_id} was not found",
        )

    try:
        db.delete(department)
        db.commit()
    except Exception:
        db.rollback()
        raise

    return {"message": "Department deleted successfully"}
