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

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| POST | `/employees` | Create an employee (returns `201 Created`) |
| GET | `/employees` | Retrieve, search, and filter employees with pagination |
| GET | `/employees/{employee_id}` | Retrieve one employee by ID |
| PUT | `/employees/{employee_id}` | Replace all fields for one employee |
| DELETE | `/employees/{employee_id}` | Delete one employee |

The create and update endpoints expect a JSON body with all employee fields:

```json
{
  "name": "Asha Kumar",
  "age": 28,
  "salary": 65000,
  "email": "asha.kumar@example.com",
  "city": "Pune"
}
```

For an ID that does not exist, the single employee, update, and delete
endpoints return `404 Not Found`. Since `PUT` replaces the employee resource,
all five fields are required; partial updates can be added later with `PATCH`.
Names and cities are trimmed and must contain 2–100 characters, age must be
18–100, salary must be a finite non-negative number, and email must be valid
and unique. Invalid request bodies return `422 Unprocessable Entity` with a
`message` and an `errors` array identifying each field. A duplicate email
returns `409 Conflict`.

The employee list accepts `skip` and `limit` for pagination (`skip` defaults
to `0`; `limit` defaults to `10` and cannot exceed `100`). The `search`
parameter performs a case-insensitive partial match against name, email, and
city. Use `name` for a name-only partial match and `city` for an exact city
filter. Filters can be combined, for example
`/employees?search=user%40&city=Pune&skip=0&limit=10`. The response includes
the matching `employees`, filtered `total`, `current_page`, `total_pages`,
`skip`, and `limit` values. `limit` is the number of records per page. For
example, if there are 23 matching employees and `limit=10`, the response has
`total_pages=3`; with `skip=10`, it has `current_page=2`. With no matches,
`total_pages` is `0`.
Sort with `sort_by=id|name|age|salary` and `sort_order=asc|desc`; defaults
are `id` and `asc`. For example,
`/employees?search=user%40&sort_by=salary&sort_order=desc&skip=0&limit=10`.
Sorting is applied after filters and before pagination. Unsupported sort
fields or directions return `422 Unprocessable Entity`.
Department and employment-status filters can be added after those fields
exist in the employee model.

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
