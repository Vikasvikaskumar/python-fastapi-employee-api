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
- City

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/employees` | Retrieve all employees |
| POST | `/employees` | Create a new employee |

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

### 5. Run the application

```bash
python -m uvicorn main:app --reload
```

## API Documentation

After starting the application, open:

- Swagger UI: http://127.0.0.1:8000/docs
- ReDoc: http://127.0.0.1:8000/redoc

## Developer

**Vikas**

GitHub: https://github.com/Vikasvikaskumar

---

*This project is part of my hands-on learning journey in Python Backend Development.*
