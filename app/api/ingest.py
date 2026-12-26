import asyncio
import io
from pathlib import Path

from fastapi import APIRouter, File, Form, HTTPException, UploadFile
from pypdf import PdfReader
from pypdf.errors import PdfReadError

from app.config import settings
from app.models.schemas import ChatMode, IngestResponse
from app.services.rag_service import ingest_document


router = APIRouter(prefix="/api", tags=["Ingestion"])


def _extract_pdf_text(raw_bytes: bytes) -> str:
    reader = PdfReader(io.BytesIO(raw_bytes))
    return "\n".join(page.extract_text() or "" for page in reader.pages)


@router.post("/ingest", response_model=IngestResponse)
async def upload_knowledge_file(
    tenant_id: str = Form(...),
    mode: ChatMode = Form(...),
    file: UploadFile = File(...),
) -> IngestResponse:
    tenant_id = tenant_id.strip()
    if not tenant_id:
        raise HTTPException(
            status_code=422,
            detail="tenant_id must not be blank.",
        )

    filename = Path(file.filename or "uploaded_document").name
    suffix = Path(filename).suffix.lower()

    if suffix not in {".pdf", ".txt", ".md"}:
        await file.close()
        raise HTTPException(
            status_code=400,
            detail="Only PDF, TXT, and MD files are supported.",
        )

    try:
        raw_bytes = await file.read(settings.max_upload_bytes + 1)
        if len(raw_bytes) > settings.max_upload_bytes:
            raise HTTPException(
                status_code=413,
                detail="The uploaded file exceeds the configured size limit.",
            )

        if suffix == ".pdf":
            try:
                text = await asyncio.to_thread(_extract_pdf_text, raw_bytes)
            except PdfReadError as exc:
                raise HTTPException(
                    status_code=400,
                    detail="The uploaded PDF is invalid or could not be read.",
                ) from exc
        else:
            try:
                text = raw_bytes.decode("utf-8-sig")
            except UnicodeDecodeError as exc:
                raise HTTPException(
                    status_code=400,
                    detail="TXT and MD files must use UTF-8 encoding.",
                ) from exc

        if not text.strip():
            raise HTTPException(
                status_code=400,
                detail="The uploaded document contains no extractable text.",
            )

        chunks_added = await ingest_document(
            tenant_id=tenant_id,
            mode=mode.value,
            filename=filename,
            text=text,
        )
        return IngestResponse(
            tenant_id=tenant_id,
            mode=mode,
            filename=filename,
            chunks_added=chunks_added,
        )
    finally:
        await file.close()
