from typing import Optional

from fastapi import APIRouter, Cookie, Header, Response

router = APIRouter()


@router.get("/set_cookie")
def set_cookie(response: Response, username: str = "guest"):
    response.set_cookie(key="session_user", value=username, max_age=3600)
    return {"message": f"Cookie set for {username}"}


@router.get("/read_cookie")
def read_cookie(session_user: Optional[str] = Cookie(default=None)):
    if session_user:
        return {"logged_in_as": session_user}
    return {"message": "No session cookie found"}


@router.get("/delete_cookie")
def delete_cookie(response: Response):
    response.delete_cookie("session_user")
    return {"message": "Cookie deleted"}


@router.get("/read_headers")
def read_headers(
    user_agent: Optional[str] = Header(default=None),
    accept_language: Optional[str] = Header(default=None),
):
    return {"user_agent": user_agent, "accept_language": accept_language}


@router.get("/custom_headers")
def custom_headers(response: Response):
    response.headers["X-App-Name"] = "FastAPI Tutorial"
    response.headers["X-Version"] = "2.0"
    return {"message": "Response has custom headers"}
