# Python FastAPI Tutorials
> Venkata Bhattaram (c)

Hands-on FastAPI tutorials organized into four progressive modules,
mirroring the structure of the Django tutorial series.

---

## Modules

### [fastapi_1](./fastapi_1/readme_fastapi_1_basics.md) — Basics
* Setting up FastAPI and Uvicorn
* Route handlers and `APIRouter`
* Path parameters and query parameters
* Response types: plain text, HTML, XML, JSON, streaming
* Splitting routes across multiple router files

```bash
cd fastapi_1
pip install fastapi uvicorn
uvicorn main:app --reload
```

---

### [fastapi_2](./fastapi_2/readme_fastapi_2_webservices.md) — Web Services
* Pydantic models for request body validation
* HTML forms and file uploads (`python-multipart`)
* Cookies and custom headers
* Custom middleware (logging, timing)
* Jinja2 HTML template rendering

```bash
cd fastapi_2
pip install fastapi uvicorn python-multipart jinja2
uvicorn main:app --reload
```

---

### [fastapi_3](./fastapi_3/readme_fastapi_3_database.md) — Database & Authentication
* PostgreSQL setup with SQLAlchemy ORM
* Database models, Pydantic schemas, CRUD operations
* Full REST API for a Loan Management system
* JWT authentication with `python-jose` and `passlib`
* User registration, login, and protected routes

```bash
cd fastapi_3
pip install fastapi uvicorn sqlalchemy psycopg2-binary python-jose[cryptography] passlib[bcrypt]
psql -U postgres -f postgresql_loan_management_db.sql
uvicorn main:app --reload
```

---

### [fastapi_4](./fastapi_4/readme_fastapi_4_advanced.md) — Advanced Features
* Dependency injection (`Depends`)
* Background tasks (`BackgroundTasks`)
* In-memory caching with TTL and `lru_cache`
* WebSocket echo and broadcast chat
* Testing with `pytest` and `TestClient`

```bash
cd fastapi_4
pip install fastapi uvicorn pytest httpx
uvicorn main:app --reload

# Run tests
pytest app_testing/ -v
```

---

## Interactive API Docs

Every FastAPI module automatically generates:

| URL | Description |
|-----|-------------|
| `http://localhost:8000/docs` | Swagger UI — try endpoints interactively |
| `http://localhost:8000/redoc` | ReDoc — clean API reference |
| `http://localhost:8000/openapi.json` | Raw OpenAPI schema |

---

## Django vs FastAPI Quick Reference

| Topic | Django | FastAPI |
|-------|--------|---------|
| Run server | `python manage.py runserver` | `uvicorn main:app --reload` |
| Route definition | `urls.py` + `views.py` | `@router.get/post/...` decorators |
| Request body | `forms.py` | Pydantic `BaseModel` |
| ORM | Django ORM | SQLAlchemy |
| Migrations | `python manage.py migrate` | `Base.metadata.create_all()` |
| Auth | djoser + DRF tokens | JWT via `python-jose` |
| API docs | Manual / drf-spectacular | Auto-generated Swagger UI |
| Tests | `django.test.TestCase` | `pytest` + `TestClient` |
| WebSockets | Django Channels | Native FastAPI `WebSocket` |
