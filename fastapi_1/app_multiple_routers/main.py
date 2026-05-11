from fastapi import FastAPI
from routers import calc_router, greetings_router

app = FastAPI(title="Multiple Routers Demo")

app.include_router(calc_router, prefix="/calc", tags=["Calc"])
app.include_router(greetings_router, prefix="/greet", tags=["Greetings"])
