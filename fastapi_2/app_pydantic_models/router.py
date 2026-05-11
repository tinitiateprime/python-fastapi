from typing import List, Optional

from fastapi import APIRouter
from pydantic import BaseModel, Field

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
