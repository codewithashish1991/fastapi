from typing import Annotated

from fastapi import UploadFile
import os

UPLOAD_FOLDER = os.path.join(os.getcwd(), "images")

# create folder if it doesn't exist
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

async def uploadFile(file: UploadFile) -> dict:
    file_loc = os.path.join(UPLOAD_FOLDER, file.filename)
    with open(file_loc, "wb") as buffer:
        buffer.write(await file.read())

    return {
        "filename" : file.filename,
        "content-type": file.content_type,
        "saved_to": file_loc,
        "message": "file uploaded successfully"
    }