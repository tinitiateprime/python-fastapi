from typing import Optional

from fastapi import APIRouter, Depends, Header, HTTPException, Query

router = APIRouter()


def get_pagination(
    page: int = Query(default=1, ge=1),
    size: int = Query(default=10, ge=1, le=100),
):
    return {"page": page, "size": size, "offset": (page - 1) * size}


def verify_api_key(x_api_key: Optional[str] = Header(default=None)):
    if x_api_key != "my-secret-api-key":
        raise HTTPException(status_code=403, detail="Invalid or missing API key")
    return x_api_key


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


@router.get("/combined")
def combined(
    pagination: dict = Depends(get_pagination),
    api_key: str = Depends(verify_api_key),
):
    return {"pagination": pagination, "authorized": True}
