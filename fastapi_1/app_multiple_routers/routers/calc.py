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
