import io

from fastapi import APIRouter
from fastapi.responses import (
    HTMLResponse,
    JSONResponse,
    PlainTextResponse,
    Response,
    StreamingResponse,
)

router = APIRouter()


@router.get("/plain_text", response_class=PlainTextResponse)
def plain_text():
    return "This is plain text from FastAPI"


@router.get("/html", response_class=HTMLResponse)
def html_response():
    return "<html><body><h1>Hello from FastAPI</h1><p>This is HTML.</p></body></html>"


@router.get("/xml")
def xml_response():
    xml_content = """<?xml version="1.0" encoding="UTF-8"?>
<message>
    <text>Hello from FastAPI XML response</text>
    <status>success</status>
</message>"""
    return Response(content=xml_content, media_type="application/xml")


@router.get("/json")
def json_response():
    return JSONResponse(
        content={"framework": "FastAPI", "version": "0.100+", "status": "running"}
    )


@router.get("/stream")
def stream_response():
    def generate():
        for chunk in ["FastAPI ", "Streaming ", "Response ", "Example"]:
            yield chunk

    return StreamingResponse(generate(), media_type="text/plain")
