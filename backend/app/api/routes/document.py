from pathlib import Path

from fastapi import APIRouter, UploadFile, File

from app.services.document_service import process_document

router = APIRouter(
    prefix="/documents",
    tags=["Documents"]
)

UPLOAD_DIR = "uploads"

Path(UPLOAD_DIR).mkdir(exist_ok=True)


@router.post("/upload")
async def upload_document(
    file: UploadFile = File(...)
):

    file_path = Path(UPLOAD_DIR) / file.filename

    with open(file_path, "wb") as buffer:
        buffer.write(await file.read())

    chunks = process_document(
        str(file_path)
    )

    return {
        "filename": file.filename,
        "chunks_created": chunks,
        "message": "Document Indexed Successfully"
    }