import time
from functools import lru_cache

from fastapi import APIRouter, Query

router = APIRouter()

_cache: dict = {}
CACHE_TTL = 30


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
