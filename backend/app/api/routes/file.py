import hashlib
from pathlib import Path
from typing import Callable
import uuid

from fastapi import HTTPException, UploadFile, status
from pydantic import BaseModel

HEADER_LEN = 12  # enough bytes to identify all formats below
UPLOAD_DIR = Path("uploads")
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
CHUNK_SIZE = 1024 * 1024  # read 1 MB at a time
MAX_BYTES = 500 * 1024 * 1024  # 500 MB per video

def _is_mp4_family(h: bytes) -> bool: # mp4, m4v, mov: "ftyp" box at offset 4
    return h[4: 8] == b"ftyp"

def _is_matroska(h: bytes) -> bool:  # webm, mkv: EBML header
    return h[:4] == b"\x1a\x45\xdf\xa3"

def _is_avi(h: bytes) -> bool:
    return h[:4] == b"RIFF" and h[8:12] == b"AVI " 
    
ALLOWED_VIDEO: dict[str, Callable[[bytes], bool]] = {
    ".mp4": _is_mp4_family,
    ".m4v": _is_mp4_family,
    ".mov": _is_mp4_family,
    ".webm": _is_matroska,
    ".mkv": _is_matroska,
    ".avi": _is_avi,
}


class UploadResult(BaseModel):
    id: str
    original_name: str
    stored_name: str
    size: int
    sha256: str
    content_type: str | None
    
    
async def save_upload(file: UploadFile)-> UploadResult:
    """Validate and stream one upload to disk without loading it all into memory"""
    original_filename = file.filename or ""
    ext = Path(original_filename).suffix.lower()
    
    # 1. Extension allow list 
    if ext not in ALLOWED_VIDEO:
        raise HTTPException(
            status.HTTP_415_UNSUPPORTED_MEDIA_TYPE,
            "File content is not a valid video for its extension",
        )
    # 2. Header check: does the content really match the extension?
    head = await file.read(HEADER_LEN)
    if not ALLOWED_VIDEO[ext](head):
        raise HTTPException(
            status.HTTP_415_UNSUPPORTED_MEDIA_TYPE,
            "File content is not a valid video for its extension",
        )
    
    await file.seek(0)
    
    # 3. Never use the client's filename on disk (path traversal, collisions)
    file_id = uuid.uuid4().hex
    stored_name = f"{file_id}{ext}"
    dest = UPLOAD_DIR / stored_name
    
    # 4. Stream to disk in chunks, enforcing size and hashing as we gi
    sha = hashlib.sha256()
    
    try:
        with dest.open("wb") as out:
            while chunk := await file.read(CHUNK_SIZE):
                size += len(chunk)
                if size > MAX_BYTES:
                    raise HTTPException(
                        413,  # Content Too Large (constant name differs across versions)
                        f"File exceeds {MAX_BYTES / (1024 * 1024):g} MB limit",
                    )
                    sha.update(chunk)
                    await run_in_threadpool(out.write, chunk) # don't block the event loop
    except Exception:
        dest.unlink(missing_ok=True)
        raise
    finally: await file.close()
    
    return UploadResult(
        id=file_id,
        original_name=original_filename,
        stored_name=stored_name,
        size=size,
        sha256=sha.hexdigest(),
        content_type=file.content_type,
    )