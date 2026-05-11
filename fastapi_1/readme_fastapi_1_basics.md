# FastAPI Tutorial 1
> Venkata Bhattaram (c)

## FastAPI Basics

* What is FastAPI?
* Setup and Virtual Environment
* First App and ASGI Server
* HTTP Methods
* Path Parameters and Validation
* Query Parameters and Validation
* Enum Parameters
* Response Models and Status Codes
* Error Handling with HTTPException
* Response Types
* Multiple Routers

---

## What is FastAPI?

FastAPI is a modern, high-performance Python web framework for building APIs. It is built
on top of **Starlette** (the ASGI web framework) and **Pydantic** (data validation).

Key characteristics:
* **Fast**: One of the fastest Python frameworks available, on par with NodeJS and Go
* **Type-safe**: Uses Python type hints to validate request/response data automatically
* **Auto-docs**: Generates Swagger UI and ReDoc from your code — zero extra config
* **Async-ready**: Native support for `async`/`await` using Python's `asyncio`
* **Standards-based**: Built on OpenAPI and JSON Schema

### WSGI vs ASGI

| | Django / Flask | FastAPI |
|---|---|---|
| Protocol | WSGI (synchronous) | ASGI (asynchronous) |
| Server | gunicorn, uWSGI | uvicorn, hypercorn |
| Concurrency | Thread-based | Event-loop (`asyncio`) |
| WebSockets | Requires Channels | Built-in |

ASGI allows FastAPI to handle thousands of concurrent connections efficiently without
blocking threads — important for real-time features and high-load APIs.

---

## Installation and Virtual Environment

### Create a virtual environment

```bash
python -m venv venv

# Windows
venv\Scripts\activate

# macOS / Linux
source venv/bin/activate
```

### Install FastAPI and Uvicorn

```bash
pip install fastapi uvicorn
```

* **fastapi** — the web framework
* **uvicorn** — the ASGI server that runs your app (like gunicorn for Django)

---

## Project Structure

```
fastapi_1/
 |-- main.py                      <-- Main FastAPI application entry point
 |-- app_hello/
 |    +-- __init__.py
 |    +-- router.py               <-- Basic routes: no params, int param, string param, even/odd
 |-- app_path_params/
 |    +-- __init__.py
 |    +-- router.py               <-- Path and query parameter examples with validation
 |-- app_response_types/
 |    +-- __init__.py
 |    +-- router.py               <-- Plain text, HTML, XML, JSON, file stream responses
 +-- app_multiple_routers/
      +-- __init__.py
      +-- main.py                 <-- App that includes multiple sub-routers
      +-- routers/
           +-- __init__.py
           +-- calc.py            <-- Math-related routes
           +-- greetings.py      <-- Greeting routes
```

---

## STEP 1 — Create the Project Folder

```bash
mkdir fastapi_1
cd fastapi_1
```

---

## STEP 2 — Create the Main Application (`main.py`)

The `main.py` file is the entry point. It creates the `FastAPI` app instance and includes
all sub-routers using `app.include_router()`.

```python
from fastapi import FastAPI
from app_hello.router import router as hello_router
from app_path_params.router import router as path_params_router
from app_response_types.router import router as response_types_router

app = FastAPI(title="FastAPI Tutorial 1 - Basics")

app.include_router(hello_router, prefix="/hello", tags=["Hello"])
app.include_router(path_params_router, prefix="/path_params", tags=["Path Params"])
app.include_router(response_types_router, prefix="/response_types", tags=["Response Types"])
```

The `prefix` is prepended to every route in that router. The `tags` group them in the
Swagger UI.

---

## HTTP Methods

FastAPI supports all standard HTTP methods as decorators on the router or app:

| Decorator | HTTP Method | Typical Use |
|---|---|---|
| `@router.get()` | GET | Read / retrieve data |
| `@router.post()` | POST | Create a new resource |
| `@router.put()` | PUT | Replace a resource completely |
| `@router.patch()` | PATCH | Partially update a resource |
| `@router.delete()` | DELETE | Remove a resource |

```python
@router.get("/items/{id}")       # Read one item
@router.get("/items")            # Read all items
@router.post("/items")           # Create item
@router.put("/items/{id}")       # Full update
@router.patch("/items/{id}")     # Partial update
@router.delete("/items/{id}")    # Delete item
```

---

## STEP 3 — Create `app_hello` Router

### `app_hello/__init__.py`
```python
```

### `app_hello/router.py`

Demonstrates basic routes: no parameters, integer parameter, string parameter, and
a route that determines if a number is even or odd.

```python
from fastapi import APIRouter
from fastapi.responses import JSONResponse

router = APIRouter()

@router.get("/")
def welcome():
    return {"message": "Welcome to FastAPI!"}

@router.get("/int_param/{num}")
def int_param(num: int):
    return {"received_integer": num}

@router.get("/str_param/{name}")
def str_param(name: str):
    return {"received_string": name}

@router.get("/even_or_odd/{num}")
def even_or_odd(num: int):
    result = "even" if num % 2 == 0 else "odd"
    return {"number": num, "result": result}
```

The type annotation `num: int` does two things automatically:
1. **Converts** the string from the URL to an integer
2. **Validates** it — FastAPI returns HTTP 422 if the value cannot be converted

#### Test URLs
```
http://localhost:8000/hello/
http://localhost:8000/hello/int_param/42
http://localhost:8000/hello/str_param/FastAPI
http://localhost:8000/hello/even_or_odd/7
```

---

## STEP 4 — Create `app_path_params` Router

### `app_path_params/router.py`

Demonstrates path parameters, query parameters, and parameter validation using
`Path()` and `Query()`.

```python
from fastapi import APIRouter, Path, Query, HTTPException
from typing import Optional
from enum import Enum

router = APIRouter()

# --- Basic path parameter ---
@router.get("/item/{item_id}")
def get_item(item_id: int):
    return {"item_id": item_id}

# --- Multiple path parameters ---
@router.get("/user/{username}/post/{post_id}")
def get_user_post(username: str, post_id: int):
    return {"username": username, "post_id": post_id}

# --- Query parameters (after the ?) ---
@router.get("/search")
def search(q: str, page: int = 1, limit: int = 10):
    return {"query": q, "page": page, "limit": limit}

# --- Optional query parameters ---
@router.get("/filter")
def filter_items(category: Optional[str] = None, min_price: float = 0.0):
    return {"category": category, "min_price": min_price}
```

### Path Parameter Validation with `Path()`

`Path()` adds validation rules and metadata to path parameters:

```python
@router.get("/validated/{item_id}")
def validated_item(
    item_id: int = Path(ge=1, le=9999, description="Item ID between 1 and 9999")
):
    return {"item_id": item_id}
```

* `ge` — greater than or equal
* `le` — less than or equal
* `gt` — greater than
* `lt` — less than

FastAPI returns HTTP 422 Unprocessable Entity automatically when validation fails.

### Query Parameter Validation with `Query()`

`Query()` adds validation and constraints to query parameters:

```python
@router.get("/products")
def list_products(
    q: Optional[str] = Query(default=None, min_length=2, max_length=50),
    page: int = Query(default=1, ge=1),
    size: int = Query(default=10, ge=1, le=100),
):
    return {"q": q, "page": page, "size": size}
```

### Enum Path Parameters

Use Python `Enum` to restrict a path parameter to a fixed set of values:

```python
class Status(str, Enum):
    pending  = "pending"
    approved = "approved"
    rejected = "rejected"

@router.get("/loans/{status}")
def loans_by_status(status: Status):
    return {"status": status, "description": f"Showing {status.value} loans"}
```

FastAPI validates that the value is one of the allowed enum members and shows the
choices in Swagger UI automatically.

### Error Handling with `HTTPException`

Raise `HTTPException` to return an error response with a specific status code:

```python
from fastapi import HTTPException

ITEMS = {1: "Laptop", 2: "Phone", 3: "Tablet"}

@router.get("/items/{item_id}")
def get_item(item_id: int):
    if item_id not in ITEMS:
        raise HTTPException(status_code=404, detail=f"Item {item_id} not found")
    return {"item_id": item_id, "name": ITEMS[item_id]}
```

Common status codes used with `HTTPException`:

| Code | Meaning | When to use |
|---|---|---|
| 400 | Bad Request | Invalid input that passed type validation |
| 401 | Unauthorized | Missing or invalid authentication |
| 403 | Forbidden | Authenticated but not allowed |
| 404 | Not Found | Resource does not exist |
| 409 | Conflict | Duplicate resource (e.g., duplicate email) |
| 422 | Unprocessable Entity | FastAPI raises this automatically on type errors |
| 500 | Internal Server Error | Unhandled exception |

#### Test URLs
```
http://localhost:8000/path_params/item/5
http://localhost:8000/path_params/user/john/post/3
http://localhost:8000/path_params/search?q=fastapi&page=2&limit=5
http://localhost:8000/path_params/filter?category=books&min_price=9.99
http://localhost:8000/path_params/validated/0          <-- returns 422
http://localhost:8000/path_params/products?q=x         <-- returns 422 (min_length=2)
http://localhost:8000/path_params/loans/approved
```

---

## STEP 5 — Response Models

The `response_model` parameter on a route tells FastAPI which Pydantic model to use
for the output. This filters out fields not in the model and validates the response.

```python
from pydantic import BaseModel
from typing import Optional

class ItemIn(BaseModel):
    name: str
    price: float
    internal_code: str      # should NOT be in the response

class ItemOut(BaseModel):
    name: str
    price: float

@router.post("/items", response_model=ItemOut)
def create_item(item: ItemIn):
    return item     # internal_code is stripped from the response automatically
```

### `response_model_exclude_unset`

Return only the fields that were explicitly set (useful for PATCH endpoints):

```python
@router.patch("/items/{item_id}", response_model=ItemOut, response_model_exclude_unset=True)
def patch_item(item_id: int, item: ItemIn):
    return item
```

---

## STEP 6 — Create `app_response_types` Router

### `app_response_types/router.py`

FastAPI supports multiple response types. Use `Response`, `HTMLResponse`, `JSONResponse`,
`PlainTextResponse`, and `StreamingResponse` from `fastapi.responses`.

```python
from fastapi import APIRouter
from fastapi.responses import (
    PlainTextResponse,
    HTMLResponse,
    JSONResponse,
    StreamingResponse,
    Response,
)
import io

router = APIRouter()

@router.get("/plain_text", response_class=PlainTextResponse)
def plain_text():
    return "This is plain text from FastAPI"

@router.get("/html", response_class=HTMLResponse)
def html_response():
    return "<html><body><h1>Hello from FastAPI</h1><p>This is HTML.</p></body></html>"

@router.get("/xml")
def xml_response():
    xml_content = """<?xml version="1.0" encoding="UTF-8"?>
<message>
    <text>Hello from FastAPI XML response</text>
    <status>success</status>
</message>"""
    return Response(content=xml_content, media_type="application/xml")

@router.get("/json")
def json_response():
    return JSONResponse(content={"framework": "FastAPI", "version": "0.100+", "status": "running"})

@router.get("/stream")
def stream_response():
    def generate():
        for chunk in ["FastAPI ", "Streaming ", "Response ", "Example"]:
            yield chunk
    return StreamingResponse(generate(), media_type="text/plain")
```

### Response Type Summary

| Class | Content-Type | Use case |
|---|---|---|
| `dict` return (default) | `application/json` | Most API responses |
| `JSONResponse` | `application/json` | Custom status codes / headers |
| `PlainTextResponse` | `text/plain` | Simple text output |
| `HTMLResponse` | `text/html` | Rendered HTML pages |
| `Response` | Any | XML, CSV, custom binary |
| `StreamingResponse` | Any | Large files, chunked data |
| `FileResponse` | Any | Serve a file from disk |
| `RedirectResponse` | — | HTTP redirect |

#### Test URLs
```
http://localhost:8000/response_types/plain_text
http://localhost:8000/response_types/html
http://localhost:8000/response_types/xml
http://localhost:8000/response_types/json
http://localhost:8000/response_types/stream
```

---

## STEP 7 — Create `app_multiple_routers`

FastAPI enables splitting routes across multiple files (similar to Django's multiple views files).
Create a `routers/` sub-package with separate modules for each concern.

### Folder Structure
```
app_multiple_routers/
 |-- __init__.py
 |-- main.py
 +-- routers/
      |-- __init__.py
      |-- calc.py
      +-- greetings.py
```

### `app_multiple_routers/routers/__init__.py`
```python
from .calc import router as calc_router
from .greetings import router as greetings_router
```

### `app_multiple_routers/routers/calc.py`
```python
from fastapi import APIRouter

router = APIRouter()

@router.get("/square/{num}")
def num_square(num: float):
    return {"number": num, "square": num ** 2}

@router.get("/add/{a}/{b}")
def add(a: float, b: float):
    return {"a": a, "b": b, "sum": a + b}

@router.get("/factorial/{n}")
def factorial(n: int):
    result = 1
    for i in range(2, n + 1):
        result *= i
    return {"n": n, "factorial": result}
```

### `app_multiple_routers/routers/greetings.py`
```python
from fastapi import APIRouter

router = APIRouter()

@router.get("/hello/{name}")
def greet(name: str):
    return {"greeting": f"Hello, {name}!"}

@router.get("/farewell/{name}")
def farewell(name: str):
    return {"message": f"Goodbye, {name}!"}
```

### `app_multiple_routers/main.py`
```python
from fastapi import FastAPI
from routers import calc_router, greetings_router

app = FastAPI(title="Multiple Routers Demo")

app.include_router(calc_router, prefix="/calc", tags=["Calc"])
app.include_router(greetings_router, prefix="/greet", tags=["Greetings"])
```

#### Test URLs
```
http://localhost:8000/calc/square/5
http://localhost:8000/calc/add/3/4
http://localhost:8000/calc/factorial/6
http://localhost:8000/greet/hello/Alice
http://localhost:8000/greet/farewell/Bob
```

---

## STEP 8 — Run the Application

```bash
uvicorn main:app --reload
```

| Flag | Meaning |
|---|---|
| `main` | The Python module (`main.py`) |
| `app` | The `FastAPI()` instance inside that module |
| `--reload` | Restart the server on every file save (development only) |
| `--host 0.0.0.0` | Listen on all interfaces (needed inside Docker / VMs) |
| `--port 8080` | Change port (default is 8000) |

```bash
# Production-style (no reload, multiple workers)
uvicorn main:app --host 0.0.0.0 --port 8000 --workers 4
```

---

## STEP 9 — Interactive API Docs

FastAPI automatically generates interactive documentation:

* **Swagger UI**: `http://localhost:8000/docs`
* **ReDoc**: `http://localhost:8000/redoc`
* **OpenAPI JSON**: `http://localhost:8000/openapi.json`

These are generated from your route definitions with no additional configuration.
You can try every endpoint, send test requests, and see the full schema — all from
the browser.

To customize the docs title and description:

```python
app = FastAPI(
    title="My API",
    description="Full description of what this API does",
    version="1.0.0",
    contact={"name": "Venkata Bhattaram", "email": "bhattaram.venkata@gmail.com"},
)
```

---

## Async Route Handlers

FastAPI supports both regular (`def`) and async (`async def`) route functions.
Use `async def` when your handler calls async libraries (databases, HTTP clients):

```python
import asyncio

@router.get("/sync")
def sync_route():
    # Runs in a thread pool — does not block the event loop
    return {"type": "sync"}

@router.get("/async")
async def async_route():
    await asyncio.sleep(0)   # any awaitable call here
    return {"type": "async"}
```

* `def` routes run in a **thread pool** — safe for blocking I/O (reading files, etc.)
* `async def` routes run on the **event loop** — use for async libraries like `asyncpg`, `httpx`

---

## Comparison: Django vs FastAPI

| Django | FastAPI |
|--------|---------|
| `views.py` functions | Router functions with `@router.get/post/...` decorators |
| `urls.py` `urlpatterns` | `app.include_router()` with `prefix` |
| `HttpResponse` | `Response`, `PlainTextResponse` |
| `JsonResponse` | `JSONResponse` or return dict directly |
| `StreamingHttpResponse` | `StreamingResponse` |
| `python manage.py runserver` | `uvicorn main:app --reload` |
| Form validation in `forms.py` | Type hints + `Path()` / `Query()` validation |
| Manual serializers | `response_model` + Pydantic auto-serialization |
| No built-in API docs | Auto-generated Swagger UI at `/docs` |
| `django.core.exceptions.Http404` | `raise HTTPException(status_code=404, ...)` |
