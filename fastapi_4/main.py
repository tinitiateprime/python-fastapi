from fastapi import FastAPI
from app_dependencies.router import router as dependencies_router
from app_background_tasks.router import router as background_router
from app_caching.router import router as caching_router
from app_websockets.router import router as websockets_router

app = FastAPI(title="FastAPI Tutorial 4 - Advanced")

app.include_router(dependencies_router, prefix="/deps", tags=["Dependencies"])
app.include_router(background_router, prefix="/tasks", tags=["Background Tasks"])
app.include_router(caching_router, prefix="/cache", tags=["Caching"])
app.include_router(websockets_router, prefix="/ws", tags=["WebSockets"])
