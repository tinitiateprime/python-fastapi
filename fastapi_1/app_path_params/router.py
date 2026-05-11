from fastapi import APIRouter
from typing import Optional

router = APIRouter()


@router.get("/item/{item_id}")
def get_item(item_id: int):
    return {"item_id": item_id}


@router.get("/user/{username}/post/{post_id}")
def get_user_post(username: str, post_id: int):
    return {"username": username, "post_id": post_id}


@router.get("/search")
def search(q: str, page: int = 1, limit: int = 10):
    return {"query": q, "page": page, "limit": limit}


@router.get("/filter")
def filter_items(category: Optional[str] = None, min_price: float = 0.0):
    return {"category": category, "min_price": min_price}
