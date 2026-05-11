import os

from fastapi import APIRouter, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates

router = APIRouter()
templates = Jinja2Templates(directory=os.path.join(os.path.dirname(__file__), "templates"))


@router.get("/", response_class=HTMLResponse)
def index(request: Request):
    return templates.TemplateResponse("index.html", {
        "request": request,
        "title": "FastAPI Templates",
        "items": ["FastAPI", "Jinja2", "Python"],
    })


@router.get("/item/{item_name}", response_class=HTMLResponse)
def item_detail(request: Request, item_name: str):
    return templates.TemplateResponse("item.html", {
        "request": request,
        "item_name": item_name,
    })
