from fastapi import FastAPI
from app_hello.router import router as hello_router
from app_path_params.router import router as path_params_router
from app_response_types.router import router as response_types_router

app = FastAPI(title="FastAPI Tutorial 1 - Basics")

app.include_router(hello_router, prefix="/hello", tags=["Hello"])
app.include_router(path_params_router, prefix="/path_params", tags=["Path Params"])
app.include_router(response_types_router, prefix="/response_types", tags=["Response Types"])
