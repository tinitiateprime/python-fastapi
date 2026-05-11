from fastapi import APIRouter

router = APIRouter()


@router.get("/hello/{name}")
def greet(name: str):
    return {"greeting": f"Hello, {name}!"}


@router.get("/farewell/{name}")
def farewell(name: str):
    return {"message": f"Goodbye, {name}!"}
