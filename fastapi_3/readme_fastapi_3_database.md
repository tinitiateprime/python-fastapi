# FastAPI Tutorial 3
> Venkata Bhattaram (c)

## FastAPI Database Integration & User Authentication

* SQLAlchemy ORM with PostgreSQL
* Database Models and Schemas
* Session Management with `get_db`
* Full CRUD Web Services
* Partial Updates with PATCH
* Alembic Migrations
* JWT Token-based Authentication
* OAuth2 Password Flow
* User Management and Protected Routes

---

## Installation

```bash
pip install fastapi uvicorn sqlalchemy psycopg2-binary python-jose[cryptography] passlib[bcrypt] alembic
```

| Package | Purpose |
|---|---|
| `sqlalchemy` | ORM and database abstraction |
| `psycopg2-binary` | PostgreSQL adapter for Python |
| `python-jose[cryptography]` | JWT token creation and verification |
| `passlib[bcrypt]` | Password hashing |
| `alembic` | Database migration tool (like Django's `migrate`) |

---

## PostgreSQL Setup

Create the database and tables using the provided SQL file:

```bash
psql -U postgres -f postgresql_loan_management_db.sql
```

The `postgresql_loan_management_db.sql` creates:
* `customers` table — customer records
* `loans` table — loan applications linked to customers
* `users` table — API users for authentication

---

## Project Structure

```
fastapi_3/
 |-- readme_fastapi_3_database.md
 |-- postgresql_loan_management_db.sql  <-- Database schema + sample data
 |-- main.py                            <-- Main application entry point
 |-- database.py                        <-- SQLAlchemy engine, session, Base
 |-- app_models/
 |    +-- __init__.py
 |    +-- models.py                     <-- SQLAlchemy ORM table models
 |    +-- schemas.py                    <-- Pydantic schemas for request/response
 |-- app_crud/
 |    +-- __init__.py
 |    +-- crud.py                       <-- DB query functions (CRUD logic)
 |    +-- router.py                     <-- CRUD API endpoints
 +-- app_auth/
      +-- __init__.py
      +-- models.py                     <-- User table model
      +-- schemas.py                    <-- User schemas + token schemas
      +-- security.py                   <-- Password hashing, JWT creation/verify
      +-- router.py                     <-- Register, login, protected routes
```

---

## STEP 1 — PostgreSQL Database Schema

### `postgresql_loan_management_db.sql`

```sql
CREATE DATABASE loan_management;
\c loan_management

CREATE TABLE customers (
    customer_id SERIAL PRIMARY KEY,
    first_name  VARCHAR(50)  NOT NULL,
    last_name   VARCHAR(50)  NOT NULL,
    email       VARCHAR(100) UNIQUE NOT NULL,
    phone       VARCHAR(20),
    created_at  TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE loans (
    loan_id       SERIAL PRIMARY KEY,
    customer_id   INT REFERENCES customers(customer_id) ON DELETE CASCADE,
    loan_amount   NUMERIC(12, 2) NOT NULL,
    interest_rate NUMERIC(5, 2)  NOT NULL,
    term_months   INT            NOT NULL,
    status        VARCHAR(20)    DEFAULT 'pending',
    applied_at    TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE users (
    id              SERIAL PRIMARY KEY,
    username        VARCHAR(50)  UNIQUE NOT NULL,
    email           VARCHAR(100) UNIQUE NOT NULL,
    hashed_password VARCHAR(255) NOT NULL,
    is_active       BOOLEAN DEFAULT TRUE
);
```

### SQL Concepts Used

| SQL | Meaning |
|---|---|
| `SERIAL` | Auto-incrementing integer (like Django's `AutoField`) |
| `UNIQUE` | No duplicate values allowed in this column |
| `NOT NULL` | Column is required |
| `REFERENCES` | Foreign key — links to another table's primary key |
| `ON DELETE CASCADE` | When the parent row is deleted, delete child rows too |
| `DEFAULT` | Value to use when none is provided |

---

## STEP 2 — Database Connection (`database.py`)

```python
from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker

DATABASE_URL = "postgresql://postgres:password@localhost:5432/loan_management"

engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

class Base(DeclarativeBase):
    pass

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
```

### How `get_db` Works

`get_db` is a **generator function** used as a FastAPI dependency. The `yield` keyword
splits it into two parts:

```
Request comes in
    ↓
db = SessionLocal()        ← opens a DB session
    ↓
yield db                   ← hands the session to the route handler
    ↓
Route handler runs ...
    ↓
finally: db.close()        ← always closes the session, even on error
```

This pattern ensures the session is always closed, equivalent to Python's `with` statement.
In routes, you receive the session via `db: Session = Depends(get_db)`.

### DATABASE_URL Format

```
postgresql://<user>:<password>@<host>:<port>/<database>
```

For other databases:

| Database | URL Format |
|---|---|
| PostgreSQL | `postgresql://user:pass@localhost:5432/dbname` |
| SQLite | `sqlite:///./local.db` |
| MySQL | `mysql+pymysql://user:pass@localhost/dbname` |

---

## STEP 3 — SQLAlchemy Models (`app_models/models.py`)

```python
from sqlalchemy import Column, Integer, String, Numeric, ForeignKey, DateTime
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from database import Base

class Customer(Base):
    __tablename__ = "customers"

    customer_id = Column(Integer, primary_key=True, index=True)
    first_name  = Column(String(50), nullable=False)
    last_name   = Column(String(50), nullable=False)
    email       = Column(String(100), unique=True, nullable=False)
    phone       = Column(String(20))
    created_at  = Column(DateTime(timezone=True), server_default=func.now())

    loans = relationship("Loan", back_populates="customer")


class Loan(Base):
    __tablename__ = "loans"

    loan_id       = Column(Integer, primary_key=True, index=True)
    customer_id   = Column(Integer, ForeignKey("customers.customer_id"))
    loan_amount   = Column(Numeric(12, 2), nullable=False)
    interest_rate = Column(Numeric(5, 2), nullable=False)
    term_months   = Column(Integer, nullable=False)
    status        = Column(String(20), default="pending")
    applied_at    = Column(DateTime(timezone=True), server_default=func.now())

    customer = relationship("Customer", back_populates="loans")
```

### SQLAlchemy Column Types

| SQLAlchemy | Python | PostgreSQL |
|---|---|---|
| `Integer` | `int` | `INTEGER` |
| `String(n)` | `str` | `VARCHAR(n)` |
| `Text` | `str` | `TEXT` |
| `Boolean` | `bool` | `BOOLEAN` |
| `Float` | `float` | `FLOAT` |
| `Numeric(p, s)` | `Decimal` | `NUMERIC(p, s)` |
| `DateTime` | `datetime` | `TIMESTAMP` |
| `Date` | `date` | `DATE` |

### Relationships

`relationship()` defines how models reference each other at the Python level.
The `ForeignKey()` defines it at the database level.

```python
# Customer has many Loans
loans = relationship("Loan", back_populates="customer")

# Loan belongs to Customer
customer = relationship("Customer", back_populates="loans")
```

Access pattern:
```python
customer = db.query(Customer).first()
customer.loans          # list of Loan objects (lazy-loaded by default)
```

---

## STEP 4 — Pydantic Schemas (`app_models/schemas.py`)

Schemas define the shape of data coming in (requests) and going out (responses).
SQLAlchemy models are for the database — Pydantic schemas are for the API.

```python
from pydantic import BaseModel, EmailStr
from typing import Optional, List
from datetime import datetime

class LoanBase(BaseModel):
    loan_amount: float
    interest_rate: float
    term_months: int
    status: str = "pending"

class LoanCreate(LoanBase):
    customer_id: int

class LoanUpdate(BaseModel):
    loan_amount: Optional[float] = None
    interest_rate: Optional[float] = None
    term_months: Optional[int] = None
    status: Optional[str] = None

class LoanResponse(LoanBase):
    loan_id: int
    customer_id: int
    applied_at: datetime

    model_config = {"from_attributes": True}

class CustomerBase(BaseModel):
    first_name: str
    last_name: str
    email: str
    phone: Optional[str] = None

class CustomerCreate(CustomerBase):
    pass

class CustomerUpdate(BaseModel):
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None

class CustomerResponse(CustomerBase):
    customer_id: int
    created_at: datetime
    loans: List[LoanResponse] = []

    model_config = {"from_attributes": True}
```

### Schema Pattern: Base → Create → Response

The three-schema pattern keeps concerns separated:

| Schema | Purpose |
|---|---|
| `CustomerBase` | Shared fields (used by both Create and Response) |
| `CustomerCreate` | Fields accepted from the client (no server-generated fields like `id`) |
| `CustomerUpdate` | All fields optional — for PATCH requests |
| `CustomerResponse` | Fields returned to the client (includes `id`, timestamps, etc.) |

`model_config = {"from_attributes": True}` (previously `orm_mode = True` in Pydantic v1)
allows FastAPI to convert SQLAlchemy model objects into Pydantic schemas automatically.

---

## STEP 5 — CRUD Functions (`app_crud/crud.py`)

```python
from sqlalchemy.orm import Session
from app_models.models import Customer, Loan
from app_models.schemas import CustomerCreate, LoanCreate

def get_customers(db: Session, skip: int = 0, limit: int = 100):
    return db.query(Customer).offset(skip).limit(limit).all()

def get_customer(db: Session, customer_id: int):
    return db.query(Customer).filter(Customer.customer_id == customer_id).first()

def create_customer(db: Session, customer: CustomerCreate):
    db_customer = Customer(**customer.model_dump())
    db.add(db_customer)
    db.commit()
    db.refresh(db_customer)
    return db_customer

def update_customer(db: Session, customer_id: int, customer: CustomerCreate):
    db_customer = get_customer(db, customer_id)
    if db_customer:
        for key, value in customer.model_dump().items():
            setattr(db_customer, key, value)
        db.commit()
        db.refresh(db_customer)
    return db_customer

def patch_customer(db: Session, customer_id: int, updates: dict):
    db_customer = get_customer(db, customer_id)
    if db_customer:
        for key, value in updates.items():
            setattr(db_customer, key, value)
        db.commit()
        db.refresh(db_customer)
    return db_customer

def delete_customer(db: Session, customer_id: int):
    db_customer = get_customer(db, customer_id)
    if db_customer:
        db.delete(db_customer)
        db.commit()
    return db_customer
```

### SQLAlchemy Session Operations

| Operation | Code |
|---|---|
| Query all | `db.query(Model).all()` |
| Query with filter | `db.query(Model).filter(Model.field == value).first()` |
| Add new record | `db.add(obj)` then `db.commit()` |
| Update record | `setattr(obj, field, value)` then `db.commit()` |
| Delete record | `db.delete(obj)` then `db.commit()` |
| Refresh from DB | `db.refresh(obj)` — reload after commit |
| Rollback | `db.rollback()` — undo uncommitted changes |

---

## STEP 6 — CRUD API Endpoints (`app_crud/router.py`)

```python
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from database import get_db
from app_models.schemas import CustomerCreate, CustomerUpdate, CustomerResponse, LoanCreate, LoanResponse
import app_crud.crud as crud

router = APIRouter()

@router.get("/customers", response_model=List[CustomerResponse])
def list_customers(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    return crud.get_customers(db, skip=skip, limit=limit)

@router.get("/customers/{customer_id}", response_model=CustomerResponse)
def get_customer(customer_id: int, db: Session = Depends(get_db)):
    customer = crud.get_customer(db, customer_id)
    if not customer:
        raise HTTPException(status_code=404, detail="Customer not found")
    return customer

@router.post("/customers", response_model=CustomerResponse, status_code=201)
def create_customer(customer: CustomerCreate, db: Session = Depends(get_db)):
    return crud.create_customer(db, customer)

@router.put("/customers/{customer_id}", response_model=CustomerResponse)
def update_customer(customer_id: int, customer: CustomerCreate, db: Session = Depends(get_db)):
    updated = crud.update_customer(db, customer_id, customer)
    if not updated:
        raise HTTPException(status_code=404, detail="Customer not found")
    return updated

@router.patch("/customers/{customer_id}", response_model=CustomerResponse)
def patch_customer(customer_id: int, customer: CustomerUpdate, db: Session = Depends(get_db)):
    # exclude_unset=True: only update fields the client actually sent
    updates = customer.model_dump(exclude_unset=True)
    updated = crud.patch_customer(db, customer_id, updates)
    if not updated:
        raise HTTPException(status_code=404, detail="Customer not found")
    return updated

@router.delete("/customers/{customer_id}")
def delete_customer(customer_id: int, db: Session = Depends(get_db)):
    deleted = crud.delete_customer(db, customer_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Customer not found")
    return {"message": "Customer deleted"}
```

### PUT vs PATCH

| Method | Behavior | Body |
|---|---|---|
| `PUT` | Full replacement — all fields required | All fields |
| `PATCH` | Partial update — only changed fields | Only changed fields |

The key to PATCH is `model.model_dump(exclude_unset=True)` — this returns only
the fields that were explicitly provided in the request, leaving others untouched.

---

## STEP 7 — JWT User Authentication (`app_auth/`)

### How JWT Authentication Works

```
Client                              Server
  |                                   |
  |-- POST /auth/login (user+pass) --> |
  |                                   |-- verify password
  |                                   |-- generate JWT token (signed with SECRET_KEY)
  |<-- { access_token: "eyJ..." } ---|
  |                                   |
  |-- GET /auth/me                    |
  |   Authorization: Bearer eyJ... -->|
  |                                   |-- decode + verify token
  |                                   |-- look up user from token payload
  |<-- { id: 1, username: "alice" } --|
```

The token contains the username (in the `sub` claim) but not the password.
The server verifies the token's signature with `SECRET_KEY` on every request.

### `app_auth/models.py`
```python
from sqlalchemy import Column, Integer, String, Boolean
from database import Base

class User(Base):
    __tablename__ = "users"

    id       = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, nullable=False)
    email    = Column(String(100), unique=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    is_active = Column(Boolean, default=True)
```

### `app_auth/schemas.py`
```python
from pydantic import BaseModel
from typing import Optional

class UserCreate(BaseModel):
    username: str
    email: str
    password: str

class UserResponse(BaseModel):
    id: int
    username: str
    email: str
    is_active: bool

    model_config = {"from_attributes": True}

class Token(BaseModel):
    access_token: str
    token_type: str

class TokenData(BaseModel):
    username: Optional[str] = None
```

### `app_auth/security.py`
```python
from datetime import datetime, timedelta
from typing import Optional
from jose import JWTError, jwt
from passlib.context import CryptContext
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session
from database import get_db

SECRET_KEY = "change-this-secret-key-in-production"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")

def hash_password(password: str) -> str:
    return pwd_context.hash(password)

def verify_password(plain: str, hashed: str) -> bool:
    return pwd_context.verify(plain, hashed)

def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    to_encode = data.copy()
    expire = datetime.utcnow() + (expires_delta or timedelta(minutes=15))
    to_encode["exp"] = expire
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)

def get_current_user(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)):
    from app_auth.models import User
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username: str = payload.get("sub")
        if username is None:
            raise credentials_exception
    except JWTError:
        raise credentials_exception
    user = db.query(User).filter(User.username == username).first()
    if user is None:
        raise credentials_exception
    return user
```

### JWT Token Structure

A JWT token has three parts separated by dots: `header.payload.signature`

```
eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9   ← header (algorithm + type)
.eyJzdWIiOiJhbGljZSIsImV4cCI6MTcwMH0   ← payload (claims: sub, exp)
.SflKxwRJSMeKKF2QT4fwpMeJf36POk6yJV_   ← signature (server verifies this)
```

The payload is **base64-encoded, not encrypted** — do not store passwords or secrets in it.

### `app_auth/router.py`
```python
from datetime import timedelta
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from database import get_db
from app_auth.models import User
from app_auth.schemas import UserCreate, UserResponse, Token
from app_auth.security import (
    hash_password, verify_password, create_access_token,
    get_current_user, ACCESS_TOKEN_EXPIRE_MINUTES,
)

router = APIRouter()

@router.post("/register", response_model=UserResponse, status_code=201)
def register(user: UserCreate, db: Session = Depends(get_db)):
    if db.query(User).filter(User.username == user.username).first():
        raise HTTPException(status_code=400, detail="Username already registered")
    if db.query(User).filter(User.email == user.email).first():
        raise HTTPException(status_code=400, detail="Email already registered")
    db_user = User(
        username=user.username,
        email=user.email,
        hashed_password=hash_password(user.password),
    )
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user

@router.post("/login", response_model=Token)
def login(form: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    user = db.query(User).filter(User.username == form.username).first()
    if not user or not verify_password(form.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
        )
    token = create_access_token(
        data={"sub": user.username},
        expires_delta=timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES),
    )
    return {"access_token": token, "token_type": "bearer"}

@router.get("/me", response_model=UserResponse)
def get_me(current_user: User = Depends(get_current_user)):
    return current_user

@router.get("/protected")
def protected_route(current_user: User = Depends(get_current_user)):
    return {"message": f"Hello, {current_user.username}! This is a protected route."}
```

### `OAuth2PasswordRequestForm`

The login endpoint uses `OAuth2PasswordRequestForm` which reads a
`application/x-www-form-urlencoded` body with `username` and `password` fields.
This is the standard OAuth2 password grant format.

---

## STEP 8 — Main Application (`main.py`)

```python
from fastapi import FastAPI
from database import engine
from app_models import models
import app_auth.models as auth_models
from app_crud.router import router as crud_router
from app_auth.router import router as auth_router

# Create all tables that don't exist yet
models.Base.metadata.create_all(bind=engine)
auth_models.Base.metadata.create_all(bind=engine)

app = FastAPI(title="FastAPI Tutorial 3 - Database & Auth")

app.include_router(crud_router, prefix="/api", tags=["Loan Management CRUD"])
app.include_router(auth_router, prefix="/auth", tags=["User Authentication"])
```

---

## STEP 9 — Alembic Database Migrations

`Base.metadata.create_all()` creates tables from scratch but cannot modify existing
tables. **Alembic** handles incremental schema changes — equivalent to Django's
`makemigrations` + `migrate`.

```bash
# Initialize Alembic in your project
alembic init alembic

# Edit alembic/env.py to point to your models:
# from database import Base
# from app_models.models import Customer, Loan
# target_metadata = Base.metadata

# Generate a migration from model changes
alembic revision --autogenerate -m "add phone index"

# Apply pending migrations
alembic upgrade head

# Roll back one migration
alembic downgrade -1

# View migration history
alembic history
```

---

## STEP 10 — Run and Test

```bash
uvicorn main:app --reload
```

#### Test Auth Flow
```bash
# Register
curl -X POST "http://localhost:8000/auth/register" \
  -H "Content-Type: application/json" \
  -d '{"username":"alice","email":"alice@example.com","password":"secret123"}'

# Login (returns JWT token)
curl -X POST "http://localhost:8000/auth/login" \
  -F "username=alice" -F "password=secret123"

# Access protected route with token
curl -X GET "http://localhost:8000/auth/me" \
  -H "Authorization: Bearer <your_token_here>"
```

#### Test CRUD
```
GET    http://localhost:8000/api/customers
POST   http://localhost:8000/api/customers
GET    http://localhost:8000/api/customers/1
PUT    http://localhost:8000/api/customers/1      (full update)
PATCH  http://localhost:8000/api/customers/1      (partial update)
DELETE http://localhost:8000/api/customers/1
GET    http://localhost:8000/api/loans
POST   http://localhost:8000/api/loans
```

You can also use the Swagger UI at `http://localhost:8000/docs` — it has a built-in
"Authorize" button to enter the JWT token and test protected routes interactively.

---

## Comparison: Django vs FastAPI

| Django | FastAPI |
|--------|---------|
| `python manage.py inspectdb` | Define `Base` models manually or use `automap_base()` |
| `models.py` Django ORM | SQLAlchemy `Base` + `Column` definitions |
| `python manage.py makemigrations` | `alembic revision --autogenerate` |
| `python manage.py migrate` | `alembic upgrade head` or `Base.metadata.create_all()` |
| `djangorestframework` serializers | Pydantic schemas with `from_attributes = True` |
| `djoser` / `django.contrib.auth` | `python-jose` + `passlib` + `OAuth2PasswordBearer` |
| Token auth via djoser | JWT via `python-jose` in `security.py` |
| `ViewSet` + `Router` | `APIRouter` with individual route decorators |
| `get_object_or_404()` | `crud.get_x()` + `raise HTTPException(404, ...)` |
| `request.user` in view | `current_user: User = Depends(get_current_user)` |
| `@login_required` decorator | `Depends(get_current_user)` on the route |
