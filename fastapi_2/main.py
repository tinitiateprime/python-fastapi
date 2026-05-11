from fastapi import FastAPI
from app_pydantic_models.router import router as pydantic_router
from app_forms_files.router import router as forms_router
from app_cookies_headers.router import router as cookies_router
from app_middleware.router import router as middleware_router, LoggingMiddleware
from app_templates.router import router as templates_router

app = FastAPI(title="FastAPI Tutorial 2 - Web Services")

app.add_middleware(LoggingMiddleware)

app.include_router(pydantic_router, prefix="/models", tags=["Pydantic Models"])
app.include_router(forms_router, prefix="/forms", tags=["Forms & Files"])
app.include_router(cookies_router, prefix="/cookies", tags=["Cookies & Headers"])
app.include_router(templates_router, prefix="/templates", tags=["Templates"])
