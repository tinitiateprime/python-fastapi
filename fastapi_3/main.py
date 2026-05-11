from database import engine
from fastapi import FastAPI

import app_models.models as models
import app_auth.models as auth_models
from app_crud.router import router as crud_router
from app_auth.router import router as auth_router

models.Base.metadata.create_all(bind=engine)
auth_models.Base.metadata.create_all(bind=engine)

app = FastAPI(title="FastAPI Tutorial 3 - Database & Auth")

app.include_router(crud_router, prefix="/api", tags=["Loan Management CRUD"])
app.include_router(auth_router, prefix="/auth", tags=["User Authentication"])
