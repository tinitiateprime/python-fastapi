# FastAPI Tutorial 2
> Venkata Bhattaram (c)

## FastAPI Request Handling & Web Services

* Pydantic Models — Request Body Validation
* Field Constraints and Custom Validators
* Forms and File Uploads
* Cookies and Headers
* CORS Middleware
* Custom Middleware
* Static Files
* Jinja2 Templates

---

## Installation

```bash
pip install fastapi uvicorn python-multipart jinja2
```

* **python-multipart** — required for `Form(...)` and `UploadFile` (form data parsing)
* **jinja2** — required for `Jinja2Templates` (HTML rendering)

---

## Project Structure

```
fastapi_2/
 |-- main.py                           <-- Main application entry point
 |-- app_pydantic_models/
 |    +-- __init__.py
 |    +-- router.py                    <-- Request body with Pydantic models
 |-- app_forms_files/
 |    +-- __init__.py
 |    +-- router.py                    <-- HTML form data and file uploads
 |-- app_cookies_headers/
 |    +-- __init__.py
 |    +-- router.py                    <-- Reading and setting cookies and headers
 |-- app_middleware/
 |    +-- __init__.py
 |    +-- router.py                    <-- Custom middleware examples
 +-- app_templates/
      +-- __init__.py
      +-- router.py                    <-- Jinja2 HTML template rendering
      +-- templates/
           +-- index.html
           +-- item.html
```

---

## STEP 1 — Create the Main Application (`main.py`)

```python
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from app_pydantic_models.router import router as pydantic_router
from app_forms_files.router import router as forms_router
from app_cookies_headers.router import router as cookies_router
from app_middleware.router import router as middleware_router, LoggingMiddleware
from app_templates.router import router as templates_router

app = FastAPI(title="FastAPI Tutorial 2 - Web Services")

# Custom middleware (runs on every request)
app.add_middleware(LoggingMiddleware)

# CORS — allow browser clients from other origins to call this API
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],   # React / Vue dev server
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(pydantic_router, prefix="/models", tags=["Pydantic Models"])
app.include_router(forms_router, prefix="/forms", tags=["Forms & Files"])
app.include_router(cookies_router, prefix="/cookies", tags=["Cookies & Headers"])
app.include_router(templates_router, prefix="/templates", tags=["Templates"])
```

---

## STEP 2 — Pydantic Models (Request Body)

Pydantic models define the shape and validation of request bodies.
This replaces Django Forms for API data validation.

When a request body is expected, FastAPI reads the request body as JSON and
validates it against the Pydantic model automatically.

### `app_pydantic_models/router.py`

```python
from fastapi import APIRouter
from pydantic import BaseModel, Field, field_validator, model_validator
from typing import Optional, List

router = APIRouter()

class Item(BaseModel):
    name: str
    description: Optional[str] = None
    price: float = Field(gt=0, description="Price must be positive")
    in_stock: bool = True

class User(BaseModel):
    username: str
    email: str
    full_name: Optional[str] = None
    age: int = Field(ge=18, description="Must be 18 or older")

class Order(BaseModel):
    user: User
    items: List[Item]
    notes: Optional[str] = None

@router.post("/item")
def create_item(item: Item):
    return {"created": item}

@router.post("/user")
def create_user(user: User):
    return {"created": user}

@router.post("/order")
def create_order(order: Order):
    total = sum(i.price for i in order.items)
    return {"order": order, "total_price": total}

@router.put("/item/{item_id}")
def update_item(item_id: int, item: Item):
    return {"item_id": item_id, "updated": item}
```

#### Test with curl
```bash
curl -X POST "http://localhost:8000/models/item" \
  -H "Content-Type: application/json" \
  -d '{"name": "Laptop", "price": 999.99}'
```

---

## STEP 2b — Field Constraints and Validators

### `Field()` Constraints

`Field()` adds validation constraints and OpenAPI metadata to model fields:

```python
from pydantic import BaseModel, Field

class Product(BaseModel):
    name: str         = Field(min_length=1, max_length=100)
    price: float      = Field(gt=0, le=99999.99)
    quantity: int     = Field(ge=0, default=0)
    sku: str          = Field(pattern=r'^[A-Z]{3}-\d{4}$', description="Format: ABC-1234")
    tags: List[str]   = Field(default=[], max_length=10)
```

| Constraint | Type | Meaning |
|---|---|---|
| `gt` | number | greater than |
| `ge` | number | greater than or equal |
| `lt` | number | less than |
| `le` | number | less than or equal |
| `min_length` | str / list | minimum length |
| `max_length` | str / list | maximum length |
| `pattern` | str | regex pattern must match |

### Field Validators (Pydantic v2)

`@field_validator` runs custom logic on a single field after type conversion:

```python
from pydantic import BaseModel, field_validator

class SignupForm(BaseModel):
    username: str
    password: str
    confirm_password: str

    @field_validator("username")
    @classmethod
    def username_alphanumeric(cls, v: str) -> str:
        if not v.isalnum():
            raise ValueError("Username must be alphanumeric")
        return v.lower()

    @field_validator("password")
    @classmethod
    def password_strength(cls, v: str) -> str:
        if len(v) < 8:
            raise ValueError("Password must be at least 8 characters")
        return v
```

### Model Validators (cross-field validation)

`@model_validator` runs after all fields are validated and can compare fields:

```python
from pydantic import model_validator

class SignupForm(BaseModel):
    password: str
    confirm_password: str

    @model_validator(mode="after")
    def passwords_match(self):
        if self.password != self.confirm_password:
            raise ValueError("Passwords do not match")
        return self
```

### Nested Models and Lists

```python
class Address(BaseModel):
    street: str
    city: str
    zip_code: str

class Customer(BaseModel):
    name: str
    addresses: List[Address]      # list of nested models
    primary_address: Address      # single nested model
```

---

## STEP 3 — Forms and File Uploads

Use `Form` for HTML form data and `UploadFile` for file uploads.
Requires `python-multipart` to be installed.

**Key difference**: JSON body (`application/json`) vs Form data (`multipart/form-data`).
A single endpoint cannot mix a Pydantic body model and `Form()` — use one or the other.

### `app_forms_files/router.py`

```python
from fastapi import APIRouter, Form, File, UploadFile, HTTPException
from fastapi.responses import JSONResponse
from typing import List

router = APIRouter()

@router.post("/login")
def login(username: str = Form(...), password: str = Form(...)):
    if username == "admin" and password == "secret":
        return {"status": "success", "user": username}
    raise HTTPException(status_code=401, detail="Invalid credentials")

@router.post("/register")
def register(
    username: str = Form(...),
    email: str = Form(...),
    full_name: str = Form(default=""),
):
    return {"registered": {"username": username, "email": email, "full_name": full_name}}

@router.post("/upload")
async def upload_file(file: UploadFile = File(...)):
    contents = await file.read()
    return {
        "filename": file.filename,
        "content_type": file.content_type,
        "size_bytes": len(contents),
    }

@router.post("/upload_multiple")
async def upload_multiple(files: List[UploadFile] = File(...)):
    results = []
    for file in files:
        contents = await file.read()
        results.append({"filename": file.filename, "size_bytes": len(contents)})
    return {"uploaded_files": results}
```

### `UploadFile` Attributes

| Attribute | Type | Description |
|---|---|---|
| `file.filename` | `str` | Original filename from the client |
| `file.content_type` | `str` | MIME type (e.g. `image/png`) |
| `await file.read()` | `bytes` | Read full file content into memory |
| `await file.seek(0)` | — | Reset read position |
| `file.file` | `SpooledTemporaryFile` | Low-level file object |

### Mix Form Fields and File

```python
@router.post("/profile")
async def update_profile(
    bio: str = Form(...),
    avatar: UploadFile = File(...),
):
    return {"bio": bio, "avatar_name": avatar.filename}
```

---

## STEP 4 — Cookies and Headers

### `app_cookies_headers/router.py`

```python
from fastapi import APIRouter, Cookie, Header, Response
from typing import Optional

router = APIRouter()

@router.get("/set_cookie")
def set_cookie(response: Response, username: str = "guest"):
    response.set_cookie(key="session_user", value=username, max_age=3600)
    return {"message": f"Cookie set for {username}"}

@router.get("/read_cookie")
def read_cookie(session_user: Optional[str] = Cookie(default=None)):
    if session_user:
        return {"logged_in_as": session_user}
    return {"message": "No session cookie found"}

@router.get("/delete_cookie")
def delete_cookie(response: Response):
    response.delete_cookie("session_user")
    return {"message": "Cookie deleted"}

@router.get("/read_headers")
def read_headers(
    user_agent: Optional[str] = Header(default=None),
    accept_language: Optional[str] = Header(default=None),
):
    return {"user_agent": user_agent, "accept_language": accept_language}

@router.get("/custom_headers")
def custom_headers(response: Response):
    response.headers["X-App-Name"] = "FastAPI Tutorial"
    response.headers["X-Version"] = "2.0"
    return {"message": "Response has custom headers"}
```

### Cookie Options

```python
response.set_cookie(
    key="session_id",
    value="abc123",
    max_age=3600,          # seconds until expiry
    expires=None,          # absolute expiry datetime (alternative to max_age)
    path="/",              # cookie path scope
    domain=None,           # cookie domain scope
    secure=True,           # HTTPS only
    httponly=True,         # not accessible from JavaScript (prevents XSS)
    samesite="lax",        # CSRF protection: "strict", "lax", or "none"
)
```

### Header Naming Convention

FastAPI automatically converts HTTP header names from `kebab-case` to `snake_case`
for Python parameter names:

| HTTP Header | Python Parameter |
|---|---|
| `X-Api-Key` | `x_api_key` |
| `Accept-Language` | `accept_language` |
| `Authorization` | `authorization` |

#### Test URLs
```
http://localhost:8000/cookies/set_cookie?username=alice
http://localhost:8000/cookies/read_cookie
http://localhost:8000/cookies/delete_cookie
http://localhost:8000/cookies/read_headers
```

---

## STEP 5 — CORS Middleware

CORS (Cross-Origin Resource Sharing) is required when a frontend at a different
origin (domain/port) calls your API. Without it, the browser blocks the request.

```python
from fastapi.middleware.cors import CORSMiddleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "https://myapp.com"],
    allow_credentials=True,    # allow cookies and auth headers
    allow_methods=["GET", "POST", "PUT", "DELETE"],
    allow_headers=["*"],
)
```

To allow **all** origins (development only — not safe for production):

```python
app.add_middleware(CORSMiddleware, allow_origins=["*"])
```

---

## STEP 6 — Custom Middleware

Middleware intercepts every request and response, useful for logging, CORS, auth checks, etc.

### `app_middleware/router.py`

```python
import time
from fastapi import APIRouter, Request
from starlette.middleware.base import BaseHTTPMiddleware

router = APIRouter()

class LoggingMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        start = time.time()
        response = await call_next(request)
        duration = time.time() - start
        print(f"{request.method} {request.url.path} — {response.status_code} ({duration:.3f}s)")
        response.headers["X-Process-Time"] = str(round(duration, 4))
        return response

@router.get("/ping")
def ping():
    return {"status": "pong"}

@router.get("/slow")
def slow_endpoint():
    time.sleep(0.5)
    return {"message": "This was a slow endpoint"}
```

### Middleware Execution Order

Middleware is applied in **reverse order** of `add_middleware()` calls:

```
Request  → Middleware C → Middleware B → Middleware A → Route handler
Response ← Middleware C ← Middleware B ← Middleware A ← Route handler
```

So the first `add_middleware()` call wraps outermost.

### Request Object Properties

Inside middleware, `request` exposes:

| Property | Value |
|---|---|
| `request.method` | `"GET"`, `"POST"`, etc. |
| `request.url.path` | `"/api/items"` |
| `request.url.query` | `"page=1&size=10"` |
| `request.headers` | dict-like, e.g. `request.headers["authorization"]` |
| `request.client.host` | Client IP address |
| `await request.body()` | Raw request body as bytes |
| `await request.json()` | Parsed JSON body |

---

## STEP 7 — Static Files

Serve static assets (CSS, JS, images) with `StaticFiles`:

```python
from fastapi.staticfiles import StaticFiles

app.mount("/static", StaticFiles(directory="static"), name="static")
```

After this, files in the `static/` folder are served at:
```
http://localhost:8000/static/style.css
http://localhost:8000/static/logo.png
```

---

## STEP 8 — Jinja2 Templates

FastAPI supports Jinja2 for server-side HTML rendering, similar to Django templates.

### `app_templates/router.py`

```python
from fastapi import APIRouter, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
import os

router = APIRouter()
templates = Jinja2Templates(directory=os.path.join(os.path.dirname(__file__), "templates"))

@router.get("/", response_class=HTMLResponse)
def index(request: Request):
    return templates.TemplateResponse("index.html", {
        "request": request,
        "title": "FastAPI Templates",
        "items": ["FastAPI", "Jinja2", "Python"],
    })

@router.get("/item/{item_name}", response_class=HTMLResponse)
def item_detail(request: Request, item_name: str):
    return templates.TemplateResponse("item.html", {
        "request": request,
        "item_name": item_name,
    })
```

The `request` object **must** be included in the template context — Jinja2 needs it
for URL generation.

### Jinja2 Template Syntax

| Django Template | Jinja2 | Purpose |
|---|---|---|
| `{{ variable }}` | `{{ variable }}` | Output a variable |
| `{% if x %}` | `{% if x %}` | Conditional |
| `{% for x in list %}` | `{% for x in list %}` | Loop |
| `{% block content %}` | `{% block content %}` | Template inheritance block |
| `{% extends "base.html" %}` | `{% extends "base.html" %}` | Inherit a base template |
| `{% include "nav.html" %}` | `{% include "nav.html" %}` | Include a partial |
| `{% url 'name' %}` | `{{ request.url_for('name') }}` | Generate URL by route name |
| `{{ value\|upper }}` | `{{ value\|upper }}` | Filters (same syntax) |

### `app_templates/templates/index.html`

```html
<!DOCTYPE html>
<html>
<head><title>{{ title }}</title></head>
<body>
  <h1>{{ title }}</h1>
  <ul>
    {% for item in items %}
    <li><a href="/templates/item/{{ item }}">{{ item }}</a></li>
    {% endfor %}
  </ul>
</body>
</html>
```

### `app_templates/templates/item.html`

```html
<!DOCTYPE html>
<html>
<head><title>Item Detail</title></head>
<body>
  <h1>Item: {{ item_name }}</h1>
  <a href="/templates/">Back to list</a>
</body>
</html>
```

---

## STEP 9 — Run the Application

```bash
uvicorn main:app --reload
```

#### Test URLs
```
http://localhost:8000/docs
http://localhost:8000/templates/
http://localhost:8000/templates/item/FastAPI
```

---

## Pydantic v1 vs v2 Changes

If you're coming from older FastAPI code you may see the old Pydantic v1 style:

| Pydantic v1 (old) | Pydantic v2 (current) |
|---|---|
| `class Config: orm_mode = True` | `model_config = {"from_attributes": True}` |
| `@validator("field")` | `@field_validator("field")` |
| `@root_validator` | `@model_validator(mode="after")` |
| `.dict()` | `.model_dump()` |
| `.json()` | `.model_dump_json()` |
| `schema()` | `model_json_schema()` |

---

## Comparison: Django vs FastAPI

| Django | FastAPI |
|--------|---------|
| `forms.py` `Form` class | Pydantic `BaseModel` for JSON; `Form(...)` for HTML forms |
| `request.FILES` | `UploadFile` parameter |
| `request.COOKIES` | `Cookie(...)` parameter |
| `request.META['HTTP_*']` | `Header(...)` parameter |
| `django.middleware.base` | `BaseHTTPMiddleware` from Starlette |
| `CORS_ALLOWED_ORIGINS` in `settings.py` | `CORSMiddleware` in `app.add_middleware()` |
| `django.contrib.staticfiles` | `StaticFiles` mount with `app.mount()` |
| `{% block %}` Django templates | Jinja2 templates (same syntax) |
| `render(request, template, context)` | `templates.TemplateResponse(name, context)` |
| `forms.clean_<field>()` | `@field_validator("field")` in Pydantic |
| `forms.clean()` (cross-field) | `@model_validator(mode="after")` |
