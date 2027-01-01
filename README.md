# Employee Management API

A RESTful Employee Management API built using Python, FastAPI, MySQL, and SQLAlchemy ORM.

## Project Overview

This project demonstrates backend development using FastAPI and MySQL. It provides API endpoints to create employee records and retrieve employee data from a MySQL database.

## Technologies Used

- Python
- FastAPI
- MySQL
- SQLAlchemy ORM
- Pydantic
- PyMySQL
- Uvicorn
- Git and GitHub

## Features

- Create employee records using POST API.
- Retrieve employee records using GET API.
- Store employee information in MySQL.
- Validate incoming request data using Pydantic.
- Manage database operations using SQLAlchemy ORM.
- Interactive API documentation using Swagger UI.

## Employee Fields

- ID
- Name
- Age
- Salary
- Email
- City
- Department ID (optional)

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| POST | `/employees` | Create an employee (returns `201 Created`) |
| GET | `/employees` | Retrieve, search, and filter employees with pagination |
| GET | `/employees/{employee_id}` | Retrieve one employee by ID |
| PUT | `/employees/{employee_id}` | Replace all fields for one employee |
| DELETE | `/employees/{employee_id}` | Delete one employee |

## Department API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| POST | `/departments` | Create a department (returns `201 Created`) |
| GET | `/departments` | Search, sort, and paginate departments |
| GET | `/departments/{department_id}` | Retrieve one department by ID |
| GET | `/departments/{department_id}/employees` | Retrieve employees in a department |
| PUT | `/departments/{department_id}` | Replace a department's fields |
| DELETE | `/departments/{department_id}` | Delete a department |

Department create and update requests accept `name` and an optional
`description`. Department names must be unique. Deleting a department sets
the `department_id` of its employees to `NULL` through the database foreign
key.

Employees may be created or updated with an optional `department_id`. It must
refer to an existing department; otherwise the API returns `404 Not Found`.
Employee responses include `department_id` and a nested department summary,
or `null` when the employee is unassigned. Use
`GET /departments/{department_id}/employees?skip=0&limit=10` to list a
department's employees with pagination metadata.

The department list accepts `search`, `skip`, and `limit`. Search matches a
department name or description case-insensitively. It also accepts
`sort_by=id|name|created_at` and `sort_order=asc|desc`. The response includes
the filtered `total`, `current_page`, `total_pages`, `skip`, and `limit`
values. Example: `/departments?search=engineering&sort_by=name&sort_order=asc&skip=0&limit=10`.

```json
{
  "name": "Engineering",
  "description": "Product engineering team"
}
```

The create and update endpoints expect a JSON body with all employee fields:

```json
{
  "name": "Asha Kumar",
  "age": 28,
  "salary": 65000,
  "email": "asha.kumar@example.com",
  "city": "Pune",
  "department_id": 1
}
```

For an ID that does not exist, the single employee, update, and delete
endpoints return `404 Not Found`. Since `PUT` replaces the employee resource,
the five employee fields are required; `department_id` is optional, and
omitting or setting it to `null` clears the department assignment. Partial
updates can be added later with `PATCH`.
Names and cities are trimmed and must contain 2–100 characters, age must be
18–100, salary must be a finite non-negative number, and email must be valid
and unique. Invalid request bodies return `422 Unprocessable Entity` with a
`message` and an `errors` array identifying each field. A duplicate email
returns `409 Conflict`.

The employee list accepts `skip` and `limit` for pagination (`skip` defaults
to `0`; `limit` defaults to `10` and cannot exceed `100`). The `search`
parameter performs a case-insensitive partial match against employee name,
email, or city. Use `name` for a name-only partial match and `city` for an
exact city filter. You can also filter by `department_id`, `min_salary`, and
`max_salary`. Filters can be combined, for example:
`/employees?search=user%40&department_id=1&min_salary=50000&max_salary=100000&skip=0&limit=10`.
Salary bounds must be non-negative, and `min_salary` cannot exceed
`max_salary`.

Sort with `sort_by=id|name|age|salary` and `sort_order=asc|desc`; defaults
are `id` and `asc`. For example:
`/employees?search=user%40&department_id=1&sort_by=salary&sort_order=desc&skip=0&limit=10`.
Sorting is applied after filters and before pagination. Unsupported sort
fields or directions return `422 Unprocessable Entity`. The response includes
the matching `employees`, filtered `total`, `current_page`, `total_pages`,
`skip`, and `limit`. If there are 23 matching employees and `limit=10`, then
`total_pages` is 3; `skip=10` corresponds to `current_page=2`.

## Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/Vikasvikaskumar/python-fastapi-employee-api.git
cd python-fastapi-employee-api
```

### 2. Create a virtual environment

```bash
python -m venv venv
```

Activate on Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```bash
python -m pip install -r requirements.txt
```

`requirements.txt` records the third-party Python packages this project uses.
After adding a new package to the project, install it in the active virtual
environment and add it to this file so another developer can set up the same
project dependencies.

### 4. Configure environment variables

Create a `.env` file in the project root:

```env
DB_HOST=localhost
DB_PORT=3306
DB_USER=root
DB_PASSWORD=your_mysql_password
DB_NAME=python_backend
```

Replace the example password with your own local MySQL password. Never commit `.env` to GitHub.

### 5. Update an existing database

For a database created before the email field was added, run
`migrations/001_add_employee_email.sql` once in MySQL Workbench or the MySQL
client. The migration adds a nullable column so existing employees remain
readable, and a unique index so new email addresses cannot be duplicated.
Backfill real email addresses for existing employees before making the column
non-nullable. A new database gets the column from the SQLAlchemy model.

For an existing database, run `migrations/002_create_departments.sql` once
before starting the updated application. It creates the departments table,
adds a nullable `department_id` to employees, and creates the foreign key
relationship. If a department is deleted, MySQL sets the employees'
`department_id` values to `NULL`. SQLAlchemy's `create_all()` creates these
tables for a new database, but does not update existing tables.

### 6. Run the application

```bash
python -m uvicorn main:app --reload
```

## API Documentation

After starting the application, open:

- Swagger UI: http://127.0.0.1:8000/docs
- ReDoc: http://127.0.0.1:8000/redoc

Use Swagger UI to exercise CRUD in this order: create an employee, copy the
returned ID, retrieve that employee, update it with a complete JSON body,
retrieve it again, and delete it. Try retrieving or deleting that ID after
deletion to confirm the API returns `404 Not Found`. Try an invalid email,
an age below 18, a negative salary, and a duplicate email to inspect the
validation and conflict responses. Try
`/employees?search=user%40&skip=0&limit=10` to check broad search, then add
`city=Pune` to combine it with a city filter.

## Developer

**Vikas**

GitHub: https://github.com/Vikasvikaskumar

---

*This project is part of my hands-on learning journey in Python Backend Development.*
