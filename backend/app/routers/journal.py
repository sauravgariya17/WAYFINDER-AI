import uuid
from datetime import date
from pathlib import Path

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile, status
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session, joinedload

from app.core.config import settings
from app.core.database import get_db
from app.core.dependencies import get_current_user
from app.models.assistant import TravelMemory
from app.models.destination import Destination
from app.models.trip import Trip
from app.models.user import User
from app.schemas.domain import MemoryResponse

router = APIRouter(prefix="/journal", tags=["Travel Journal"])

ALLOWED_IMAGE_TYPES = {
    "image/jpeg": ".jpg",
    "image/png": ".png",
    "image/webp": ".webp",
}


def _validate_image_magic_bytes(data: bytes, mime: str) -> bool:
    if mime == "image/jpeg":
        return data.startswith(b"\xff\xd8\xff")
    if mime == "image/png":
        return data.startswith(b"\x89PNG\r\n\x1a\n")
    if mime == "image/webp":
        return len(data) >= 12 and data[:4] == b"RIFF" and data[8:12] == b"WEBP"
    return False


def _serialize_memory(m: TravelMemory) -> MemoryResponse:
    return MemoryResponse(
        id=m.id,
        user_id=m.user_id,
        trip_id=m.trip_id,
        trip_title=m.trip.title if m.trip else None,
        destination_id=m.destination_id,
        destination_name=m.destination.name if m.destination else None,
        title=m.title,
        story=m.story,
        memory_date=m.memory_date,
        location_name=m.location_name,
        has_image=bool(m.image_filename),
        image_url=f"/journal/{m.id}/photo" if m.image_filename else None,
        mood=m.mood,
        created_at=m.created_at,
        updated_at=m.updated_at,
    )


@router.get("/", response_model=list[MemoryResponse])
def list_memories(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    rows = (
        db.query(TravelMemory)
        .options(joinedload(TravelMemory.trip), joinedload(TravelMemory.destination))
        .filter(TravelMemory.user_id == current_user.id)
        .order_by(TravelMemory.memory_date.desc(), TravelMemory.id.desc())
        .all()
    )
    return [_serialize_memory(m) for m in rows]


@router.post("/", response_model=MemoryResponse, status_code=status.HTTP_201_CREATED)
async def create_memory(
    title: str = Form(..., min_length=2, max_length=150),
    story: str = Form(..., min_length=2, max_length=5000),
    memory_date: date = Form(...),
    location_name: str | None = Form(default=None),
    mood: str | None = Form(default=None),
    trip_id: int | None = Form(default=None),
    destination_id: int | None = Form(default=None),
    photo: UploadFile | None = File(default=None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if trip_id is not None:
        trip = db.query(Trip).filter(Trip.id == trip_id, Trip.user_id == current_user.id).first()
        if not trip:
            raise HTTPException(status_code=404, detail="Trip not found")
    if destination_id is not None:
        if not db.query(Destination.id).filter(Destination.id == destination_id).first():
            raise HTTPException(status_code=404, detail="Destination not found")

    stored_name = None
    orig_name = None
    mime_type = None

    if photo is not None and photo.filename:
        if photo.content_type not in ALLOWED_IMAGE_TYPES:
            raise HTTPException(
                status_code=400,
                detail="Only JPEG, PNG, and WebP images are allowed.",
            )
        raw = await photo.read()
        max_bytes = settings.max_upload_size_mb * 1024 * 1024
        if len(raw) > max_bytes:
            raise HTTPException(
                status_code=400,
                detail=f"Image exceeds maximum size of {settings.max_upload_size_mb} MB.",
            )
        if not _validate_image_magic_bytes(raw, photo.content_type):
            raise HTTPException(
                status_code=400,
                detail="Uploaded file contents do not match the declared image format.",
            )
        ext = ALLOWED_IMAGE_TYPES[photo.content_type]
        stored_name = f"{uuid.uuid4().hex}{ext}"
        orig_name = Path(photo.filename).name[:255]
        mime_type = photo.content_type
        dest_path = settings.upload_path / stored_name
        dest_path.write_bytes(raw)

    memory = TravelMemory(
        user_id=current_user.id,
        trip_id=trip_id,
        destination_id=destination_id,
        title=title.strip(),
        story=story.strip(),
        memory_date=memory_date,
        location_name=location_name.strip() if location_name else None,
        mood=mood.strip() if mood else None,
        image_filename=stored_name,
        image_original_name=orig_name,
        image_mime_type=mime_type,
    )
    db.add(memory)
    db.commit()
    memory = (
        db.query(TravelMemory)
        .options(joinedload(TravelMemory.trip), joinedload(TravelMemory.destination))
        .filter(TravelMemory.id == memory.id)
        .first()
    )
    return _serialize_memory(memory)


@router.get("/{memory_id}/photo")
def get_memory_photo(
    memory_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    memory = db.query(TravelMemory).filter(TravelMemory.id == memory_id).first()
    if not memory or not memory.image_filename:
        raise HTTPException(status_code=404, detail="Photo not found")
    if memory.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Access denied")
    file_path = (settings.upload_path / Path(memory.image_filename).name).resolve()
    if not file_path.is_file() or not str(file_path).startswith(str(settings.upload_path.resolve())):
        raise HTTPException(status_code=404, detail="Photo file missing")
    return FileResponse(file_path, media_type=memory.image_mime_type or "application/octet-stream")


@router.delete("/{memory_id}", status_code=204)
def delete_memory(
    memory_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    memory = db.query(TravelMemory).filter(TravelMemory.id == memory_id).first()
    if not memory:
        raise HTTPException(status_code=404, detail="Memory not found")
    if memory.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Access denied")
    if memory.image_filename:
        p = (settings.upload_path / Path(memory.image_filename).name).resolve()
        if p.is_file() and str(p).startswith(str(settings.upload_path.resolve())):
            p.unlink(missing_ok=True)
    db.delete(memory)
    db.commit()
    return None
