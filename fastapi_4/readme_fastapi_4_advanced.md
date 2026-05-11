# FastAPI Tutorial 4
> Venkata Bhattaram (c)

## FastAPI Advanced Features

* Dependency Injection — functions, classes, sub-dependencies, yield
* Lifespan Events — startup and shutdown hooks
* Background Tasks
* Caching — in-memory TTL and `lru_cache`
* WebSockets — echo and broadcast chat
* Testing with pytest, fixtures, and parametrize

---

## Installation

```bash
pip install fastapi uvicorn pytest httpx
```

* **httpx** — async HTTP client; required by FastAPI's `TestClient`

---

## Project Structure

```
fastapi_4/
 |-- readme_fastapi_4_advanced.md
 |-- main.py                              <-- Main application with lifespan event
 |-- app_dependencies/
 |    +-- __init__.py
 |    +-- router.py                       <-- Dependency injection examples
 |-- app_background_tasks/
 |    +-- __init__.py
 |    +-- router.py                       <-- Background task processing
 |-- app_caching/
 |    +-- __init__.py
 |    +-- router.py                       <-- In-memory TTL cache and lru_cache
 |-- app_websockets/
 |    +-- __init__.py
 |    +-- router.py                       <-- WebSocket echo and broadcast chat
 +-- app_testing/
      +-- __init__.py
      +-- conftest.py                     <-- Shared pytest fixtures
      +-- test_hello.py                   <-- Tests for cache endpoints
      +-- test_items.py                   <-- Tests for deps and background tasks
```

---

## STEP 1 — Lifespan Events (`main.py`)

Lifespan events replace the older `@app.on_event("startup")` pattern.
They run code before the app starts accepting requests and after it shuts down.

```python
from contextlib import asynccontextmanager
from fastapi import FastAPI
from app_dependencies.router import router as dependencies_router
from app_background_tasks.router import router as background_router
from app_caching.router import router as caching_router
from app_websockets.router import router as websockets_router

@asynccontextmanager
async def lifespan(app: FastAPI):
    # --- Startup: runs before the first request ---
    print("Application starting up...")
    # e.g. connect to database, warm up cache, load ML model
    yield
    # --- Shutdown: runs after the last request ---
    print("Application shutting down...")
    # e.g. close DB connections, flush buffers

app = FastAPI(title="FastAPI Tutorial 4 - Advanced", lifespan=lifespan)

app.include_router(dependencies_router, prefix="/deps", tags=["Dependencies"])
app.include_router(background_router, prefix="/tasks", tags=["Background Tasks"])
app.include_router(caching_router, prefix="/cache", tags=["Caching"])
app.include_router(websockets_router, prefix="/ws", tags=["WebSockets"])
```

---

## STEP 2 — Dependency Injection

FastAPI's `Depends()` system injects shared logic into route handlers.
It is more composable than Django decorators — dependencies can be reused,
stacked, and nested.

### How `Depends()` Works

```python
def my_dep():
    return 42

@router.get("/example")
def route(value = Depends(my_dep)):
    return {"value": value}  # value == 42
```

FastAPI calls `my_dep()` automatically before the route handler runs and injects
the return value.

### `app_dependencies/router.py`

```python
from fastapi import APIRouter, Depends, Header, HTTPException, Query
from typing import Optional

router = APIRouter()

# --- Function dependency: pagination ---
def get_pagination(
    page: int = Query(default=1, ge=1),
    size: int = Query(default=10, ge=1, le=100),
):
    return {"page": page, "size": size, "offset": (page - 1) * size}

# --- Function dependency: API key check ---
def verify_api_key(x_api_key: Optional[str] = Header(default=None)):
    if x_api_key != "my-secret-api-key":
        raise HTTPException(status_code=403, detail="Invalid or missing API key")
    return x_api_key

# --- Class-based dependency ---
class DatabaseDep:
    def __init__(self, db_url: str = "sqlite:///./test.db"):
        self.db_url = db_url

    def __call__(self):
        return {"connected": True, "url": self.db_url}

get_db_dep = DatabaseDep()

@router.get("/items")
def list_items(pagination: dict = Depends(get_pagination)):
    return {"pagination": pagination, "items": [f"item_{i}" for i in range(5)]}

@router.get("/secure")
def secure_endpoint(api_key: str = Depends(verify_api_key)):
    return {"message": "Access granted", "key_used": api_key}

@router.get("/db_status")
def db_status(db=Depends(get_db_dep)):
    return {"database": db}

# --- Stacked / combined dependencies ---
@router.get("/combined")
def combined(
    pagination: dict = Depends(get_pagination),
    api_key: str = Depends(verify_api_key),
):
    return {"pagination": pagination, "authorized": True}
```

### Three Ways to Write Dependencies

**1. Function dependency** — simplest form:
```python
def common_params(q: str = "", skip: int = 0, limit: int = 10):
    return {"q": q, "skip": skip, "limit": limit}
```

**2. Class-based dependency** — configurable, re-usable:
```python
class Paginator:
    def __init__(self, default_size: int = 10):
        self.default_size = default_size

    def __call__(self, page: int = 1, size: int = None):
        size = size or self.default_size
        return {"page": page, "size": size}

small_pages = Paginator(default_size=5)
large_pages = Paginator(default_size=50)
```

**3. `yield` dependency** — with setup and teardown (e.g. database sessions):
```python
def get_db():
    db = SessionLocal()
    try:
        yield db        # route handler receives db here
    finally:
        db.close()      # always runs after the route, even on error
```

### Sub-Dependencies

Dependencies can themselves depend on other dependencies:

```python
def get_token(authorization: str = Header(...)):
    return authorization.split(" ")[1]   # extract token from "Bearer <token>"

def get_current_user(token: str = Depends(get_token), db = Depends(get_db)):
    # uses both get_token and get_db
    return db.query(User).filter(User.token == token).first()

@router.get("/me")
def profile(user = Depends(get_current_user)):
    return user
```

FastAPI builds and caches the dependency tree automatically.

#### Test
```
GET http://localhost:8000/deps/items?page=2&size=5
GET http://localhost:8000/deps/secure   (Header: X-Api-Key: my-secret-api-key)
GET http://localhost:8000/deps/db_status
```

---

## STEP 3 — Background Tasks

Background tasks run **after** the response is sent back to the client.
The client does not wait for them — response is immediate.

Use for: sending emails, writing audit logs, resizing images, pushing to a queue.

For heavy processing (minutes, distributed workers), use Celery or ARQ instead.

### `app_background_tasks/router.py`

```python
import time
from fastapi import APIRouter, BackgroundTasks
from pydantic import BaseModel

router = APIRouter()

task_log = []

def send_email(email: str, subject: str, body: str):
    time.sleep(1)
    task_log.append({
        "type": "email",
        "to": email,
        "subject": subject,
        "body": body,
        "status": "sent",
    })
    print(f"[BG] Email sent to {email}: {subject}")

def write_audit_log(action: str, user: str):
    task_log.append({"type": "audit", "action": action, "user": user})
    print(f"[BG] Audit: {user} performed {action}")

class OrderRequest(BaseModel):
    user_email: str
    product: str
    quantity: int

@router.post("/order")
def place_order(order: OrderRequest, background_tasks: BackgroundTasks):
    background_tasks.add_task(
        send_email,
        email=order.user_email,
        subject="Order Confirmation",
        body=f"You ordered {order.quantity}x {order.product}",
    )
    background_tasks.add_task(write_audit_log, action="place_order", user=order.user_email)
    return {"message": "Order placed", "product": order.product}

@router.get("/log")
def get_log():
    return {"task_log": task_log}
```

### How Background Tasks Execute

```
POST /order  →  route runs  →  response sent  →  send_email() runs
                                                →  write_audit_log() runs
```

Both tasks run in the same process, in the background thread pool.
Multiple tasks added to `background_tasks` run sequentially in the order added.

---

## STEP 4 — Caching

FastAPI does not have built-in caching, but you can implement it with a simple
in-memory dict (for development) or Redis (for production).

### `app_caching/router.py`

```python
import time
from functools import lru_cache
from fastapi import APIRouter, Query

router = APIRouter()

_cache: dict = {}
CACHE_TTL = 30  # seconds

def cache_set(key: str, value, ttl: int = CACHE_TTL):
    _cache[key] = {"value": value, "expires_at": time.time() + ttl}

def cache_get(key: str):
    entry = _cache.get(key)
    if entry and time.time() < entry["expires_at"]:
        return entry["value"]
    _cache.pop(key, None)
    return None

def expensive_computation(n: int) -> dict:
    time.sleep(0.5)
    return {"input": n, "result": sum(range(n + 1)), "computed_at": time.time()}

@router.get("/compute/{n}")
def compute_with_cache(n: int):
    key = f"compute_{n}"
    cached = cache_get(key)
    if cached:
        return {"source": "cache", **cached}
    result = expensive_computation(n)
    cache_set(key, result)
    return {"source": "computed", **result}

@router.get("/clear")
def clear_cache():
    _cache.clear()
    return {"message": "Cache cleared"}

@router.get("/status")
def cache_status():
    now = time.time()
    active = {k: v for k, v in _cache.items() if now < v["expires_at"]}
    return {"active_keys": list(active.keys()), "count": len(active)}

@lru_cache(maxsize=128)
def get_config(env: str) -> dict:
    return {"env": env, "debug": env == "dev", "max_connections": 10}

@router.get("/config")
def read_config(env: str = Query(default="prod")):
    return get_config(env)
```

### In-Memory Cache vs Redis

| | In-Memory Dict | Redis |
|---|---|---|
| Setup | None | `pip install redis` + Redis server |
| Scope | Single process | Shared across all workers/servers |
| Persistence | Lost on restart | Survives restarts (if configured) |
| Use case | Development, single-server | Production, multi-worker |

### `lru_cache` vs Manual Cache

| | `@lru_cache` | Manual dict cache |
|---|---|---|
| TTL support | No | Yes |
| Max size | Yes (LRU eviction) | Manual |
| Best for | Config, lookup tables | API response caching with expiry |

#### Test URLs
```
GET http://localhost:8000/cache/compute/100  (first call: ~0.5s, second: instant)
GET http://localhost:8000/cache/status
GET http://localhost:8000/cache/clear
GET http://localhost:8000/cache/config?env=dev
```

---

## STEP 5 — WebSockets

FastAPI has built-in WebSocket support for real-time bidirectional communication,
without needing Django Channels or any extra package.

### `app_websockets/router.py`

```python
from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from typing import List

router = APIRouter()

class ConnectionManager:
    def __init__(self):
        self.active: List[WebSocket] = []

    async def connect(self, ws: WebSocket):
        await ws.accept()
        self.active.append(ws)

    def disconnect(self, ws: WebSocket):
        self.active.remove(ws)

    async def broadcast(self, message: str):
        for connection in self.active:
            await connection.send_text(message)

manager = ConnectionManager()

@router.websocket("/echo")
async def websocket_echo(websocket: WebSocket):
    await websocket.accept()
    try:
        while True:
            data = await websocket.receive_text()
            await websocket.send_text(f"Echo: {data}")
    except WebSocketDisconnect:
        pass

@router.websocket("/chat/{room}")
async def websocket_chat(websocket: WebSocket, room: str):
    await manager.connect(websocket)
    try:
        while True:
            data = await websocket.receive_text()
            await manager.broadcast(f"[{room}] {data}")
    except WebSocketDisconnect:
        manager.disconnect(websocket)
        await manager.broadcast(f"[{room}] A user left the chat")
```

### WebSocket Message Types

| Method | Direction | Data type |
|---|---|---|
| `await ws.send_text(str)` | Server → Client | Text |
| `await ws.receive_text()` | Client → Server | Text |
| `await ws.send_json(dict)` | Server → Client | JSON |
| `await ws.receive_json()` | Client → Server | JSON |
| `await ws.send_bytes(bytes)` | Server → Client | Binary |
| `await ws.receive_bytes()` | Client → Server | Binary |

### Test WebSockets in the Browser

Open your browser console and run:
```javascript
const ws = new WebSocket("ws://localhost:8000/ws/echo");
ws.onmessage = (e) => console.log("Received:", e.data);
ws.send("Hello FastAPI!");
```

Or with the command-line tool `wscat`:
```bash
npm install -g wscat
wscat -c ws://localhost:8000/ws/echo
# Type a message and press Enter to send it
```

---

## STEP 6 — Testing with pytest

FastAPI provides a `TestClient` (built on `httpx`) for testing without running a live server.
Equivalent to Django's `django.test.Client`.

### `app_testing/conftest.py` — Shared Fixtures

`conftest.py` is picked up automatically by pytest. Fixtures defined here are available
to all test files in the same directory.

```python
import pytest
from fastapi.testclient import TestClient
from main import app

@pytest.fixture(scope="module")
def client():
    with TestClient(app) as c:
        yield c

@pytest.fixture(autouse=True)
def clear_cache(client):
    client.get("/cache/clear")
```

* `scope="module"` — the client is created once per test file (faster than once per test)
* `autouse=True` — `clear_cache` runs automatically before every test without being called explicitly

### `app_testing/test_hello.py`

```python
from fastapi.testclient import TestClient
from main import app

client = TestClient(app)

def test_compute_returns_result():
    client.get("/cache/clear")
    response = client.get("/cache/compute/5")
    assert response.status_code == 200
    data = response.json()
    assert data["result"] == 15
    assert "source" in data

def test_compute_is_cached():
    client.get("/cache/clear")
    r1 = client.get("/cache/compute/10")
    r2 = client.get("/cache/compute/10")
    assert r1.json()["source"] == "computed"
    assert r2.json()["source"] == "cache"

def test_cache_status():
    response = client.get("/cache/status")
    assert response.status_code == 200
    assert "active_keys" in response.json()

def test_cache_clear():
    client.get("/cache/compute/99")
    response = client.get("/cache/clear")
    assert response.status_code == 200
    assert response.json()["message"] == "Cache cleared"
```

### `app_testing/test_items.py`

```python
from fastapi.testclient import TestClient
from main import app

client = TestClient(app)

def test_list_items_default_pagination():
    response = client.get("/deps/items")
    assert response.status_code == 200
    data = response.json()
    assert "pagination" in data
    assert data["pagination"]["page"] == 1
    assert data["pagination"]["size"] == 10
    assert data["pagination"]["offset"] == 0

def test_list_items_custom_pagination():
    response = client.get("/deps/items?page=3&size=5")
    assert response.status_code == 200
    pagination = response.json()["pagination"]
    assert pagination["page"] == 3
    assert pagination["size"] == 5
    assert pagination["offset"] == 10

def test_secure_endpoint_no_key():
    response = client.get("/deps/secure")
    assert response.status_code == 403

def test_secure_endpoint_wrong_key():
    response = client.get("/deps/secure", headers={"X-Api-Key": "wrong-key"})
    assert response.status_code == 403

def test_secure_endpoint_with_correct_key():
    response = client.get("/deps/secure", headers={"X-Api-Key": "my-secret-api-key"})
    assert response.status_code == 200
    assert response.json()["message"] == "Access granted"

def test_place_order():
    payload = {"user_email": "test@example.com", "product": "Book", "quantity": 2}
    response = client.post("/tasks/order", json=payload)
    assert response.status_code == 200
    assert response.json()["product"] == "Book"
    assert response.json()["message"] == "Order placed"
```

### Parametrize Tests

Use `@pytest.mark.parametrize` to run one test function with many inputs:

```python
import pytest
from fastapi.testclient import TestClient
from main import app

client = TestClient(app)

@pytest.mark.parametrize("n,expected", [
    (0,  0),
    (1,  1),
    (5,  15),
    (10, 55),
])
def test_compute_sum(n, expected):
    client.get("/cache/clear")
    response = client.get(f"/cache/compute/{n}")
    assert response.status_code == 200
    assert response.json()["result"] == expected

@pytest.mark.parametrize("page,size,expected_offset", [
    (1, 10, 0),
    (2, 10, 10),
    (3, 5,  10),
    (4, 25, 75),
])
def test_pagination_offset(page, size, expected_offset):
    response = client.get(f"/deps/items?page={page}&size={size}")
    assert response.json()["pagination"]["offset"] == expected_offset
```

### Override Dependencies in Tests

Replace a real dependency (e.g. a real database) with a fake one for testing:

```python
from fastapi.testclient import TestClient
from main import app
from app_dependencies.router import verify_api_key

def fake_api_key():
    return "test-key"

app.dependency_overrides[verify_api_key] = fake_api_key

client = TestClient(app)

def test_secure_without_header():
    # no header needed — dependency is overridden
    response = client.get("/deps/secure")
    assert response.status_code == 200
```

#### Run Tests
```bash
# Run all tests with verbose output
pytest app_testing/ -v

# Run a specific test file
pytest app_testing/test_hello.py -v

# Run tests matching a name pattern
pytest app_testing/ -k "pagination" -v

# Run with coverage report
pip install pytest-cov
pytest app_testing/ --cov=. --cov-report=term-missing
```

---

## STEP 7 — Run the Application

```bash
uvicorn main:app --reload
```

Interactive docs: `http://localhost:8000/docs`

---

## Async vs Sync in Routes

FastAPI supports both `def` and `async def` route handlers:

```python
@router.get("/sync")
def sync_route():
    # Runs in a thread pool — safe for blocking I/O (file reads, slow libs)
    time.sleep(1)
    return {"type": "sync"}

@router.get("/async")
async def async_route():
    # Runs on the event loop — use with async libraries (asyncpg, httpx, aiofiles)
    await asyncio.sleep(1)
    return {"type": "async"}
```

Rule of thumb:
* Use `async def` when calling `await`-able functions
* Use `def` when using regular blocking libraries — FastAPI runs it in a thread pool
* Never call `time.sleep()` in an `async def` route — it blocks the event loop

---

## Comparison: Django vs FastAPI

| Django | FastAPI |
|--------|---------|
| `python manage.py <command>` | Custom CLI scripts or `typer` library |
| `AppConfig.ready()` for startup | `lifespan` context manager |
| `django.core.cache` | Manual dict / `redis` / `fastapi-cache2` |
| `django.test.TestCase` | `pytest` + `TestClient` from FastAPI |
| `django.test.Client` | `TestClient(app)` from `fastapi.testclient` |
| `@pytest.fixture` is supported | `conftest.py` + `@pytest.fixture` (same) |
| Celery for background tasks | `BackgroundTasks` (lightweight) or Celery / ARQ |
| Django Channels for WebSockets | Native `WebSocket` support in FastAPI |
| `@decorator` on views | `Depends(...)` for shared logic |
| `@override_settings` in tests | `app.dependency_overrides[dep] = fake` |
