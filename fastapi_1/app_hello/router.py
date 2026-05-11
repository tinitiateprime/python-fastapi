from fastapi import APIRouter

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
