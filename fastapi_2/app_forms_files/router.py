from typing import List

from fastapi import APIRouter, File, Form, HTTPException, UploadFile

router = APIRouter()


@router.post("/login")
def login(username: str = Form(...), password: str = Form(...)):
    if username == "admin" and password == "secret":
        return {"status": "success", "user": username}
    raise HTTPException(status_code=401, detail="Invalid credentials")


@router.post("/register")
def register(
    username: str = Form(...),
    email: str = Form(...),
    full_name: str = Form(default=""),
):
    return {"registered": {"username": username, "email": email, "full_name": full_name}}


@router.post("/upload")
async def upload_file(file: UploadFile = File(...)):
    contents = await file.read()
    return {
        "filename": file.filename,
        "content_type": file.content_type,
        "size_bytes": len(contents),
    }


@router.post("/upload_multiple")
async def upload_multiple(files: List[UploadFile] = File(...)):
    results = []
    for file in files:
        contents = await file.read()
        results.append({"filename": file.filename, "size_bytes": len(contents)})
    return {"uploaded_files": results}
