from fastapi import FastAPI, APIRouter, HTTPException, Header, Depends, UploadFile, File, Form
from fastapi.responses import Response
from starlette.concurrency import run_in_threadpool
from storage import init_storage, put_object, get_object
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
import os
import logging
from pathlib import Path
from pydantic import BaseModel, Field, ConfigDict, EmailStr
from typing import List, Optional, Literal
import uuid
from datetime import datetime, timezone


ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ['DB_NAME']]
ADMIN_PASSCODE = os.environ['ADMIN_PASSCODE']

app = FastAPI()
api_router = APIRouter(prefix="/api")

QuoteStatus = Literal["new", "contacted", "scheduled", "completed", "closed"]


class QuoteCreate(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    phone: str = Field(min_length=6, max_length=30)
    email: Optional[str] = Field(default=None, max_length=120)
    suburb: str = Field(min_length=2, max_length=80)
    service: str = Field(min_length=2, max_length=80)
    property_type: str = Field(default="Residential", max_length=40)
    message: Optional[str] = Field(default=None, max_length=2000)


class Quote(QuoteCreate):
    model_config = ConfigDict(extra="ignore")
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    status: QuoteStatus = "new"
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


class StatusUpdate(BaseModel):
    status: QuoteStatus


class AdminLogin(BaseModel):
    passcode: str


class GalleryPhoto(BaseModel):
    model_config = ConfigDict(extra="ignore")
    id: str
    title: str
    sub: str
    content_type: str
    size: int
    created_at: datetime
    url: str = ""


class GalleryUpdate(BaseModel):
    title: Optional[str] = Field(default=None, max_length=80)
    sub: Optional[str] = Field(default=None, max_length=160)


ALLOWED_IMAGE_TYPES = {"image/jpeg", "image/png", "image/webp"}
MAX_IMAGE_BYTES = 10 * 1024 * 1024


def require_admin(x_admin_passcode: str = Header(default="")):
    if x_admin_passcode != ADMIN_PASSCODE:
        raise HTTPException(status_code=401, detail="Invalid passcode")
    return True


def parse_photo(doc: dict) -> GalleryPhoto:
    if isinstance(doc.get("created_at"), str):
        doc["created_at"] = datetime.fromisoformat(doc["created_at"])
    doc["url"] = f"/api/gallery/{doc['id']}/image"
    return GalleryPhoto(**doc)


def parse_quote(doc: dict) -> Quote:
    if isinstance(doc.get("created_at"), str):
        doc["created_at"] = datetime.fromisoformat(doc["created_at"])
    return Quote(**doc)


@api_router.get("/")
async def root():
    return {"message": "Big Rickie's API is running"}


@api_router.post("/quotes", response_model=Quote, status_code=201)
async def create_quote(payload: QuoteCreate):
    quote = Quote(**payload.model_dump())
    doc = quote.model_dump()
    doc["created_at"] = doc["created_at"].isoformat()
    await db.quotes.insert_one(doc)
    logger.info("New quote enquiry from %s (%s)", quote.name, quote.service)
    return quote


@api_router.post("/admin/login")
async def admin_login(payload: AdminLogin):
    if payload.passcode != ADMIN_PASSCODE:
        raise HTTPException(status_code=401, detail="Invalid passcode")
    return {"ok": True}


@api_router.get("/admin/quotes", response_model=List[Quote])
async def list_quotes(status: Optional[str] = None, _: bool = Depends(require_admin)):
    query = {"status": status} if status else {}
    docs = await db.quotes.find(query, {"_id": 0}).sort("created_at", -1).to_list(2000)
    return [parse_quote(d) for d in docs]


@api_router.patch("/admin/quotes/{quote_id}/status", response_model=Quote)
async def update_quote_status(quote_id: str, payload: StatusUpdate, _: bool = Depends(require_admin)):
    result = await db.quotes.find_one_and_update(
        {"id": quote_id}, {"$set": {"status": payload.status}}, projection={"_id": 0}, return_document=True
    )
    if not result:
        raise HTTPException(status_code=404, detail="Quote not found")
    return parse_quote(result)


@api_router.delete("/admin/quotes/{quote_id}", status_code=204)
async def delete_quote(quote_id: str, _: bool = Depends(require_admin)):
    result = await db.quotes.delete_one({"id": quote_id})
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Quote not found")


@api_router.get("/gallery", response_model=List[GalleryPhoto])
async def list_gallery():
    docs = await db.gallery_photos.find({"is_deleted": False}, {"_id": 0}).sort("created_at", 1).to_list(500)
    return [parse_photo(d) for d in docs]


@api_router.get("/gallery/hidden-builtins", response_model=List[str])
async def hidden_builtins():
    doc = await db.gallery_settings.find_one({"key": "hidden_builtins"}, {"_id": 0})
    return doc["ids"] if doc else []


@api_router.get("/gallery/builtin-overrides")
async def builtin_overrides():
    doc = await db.gallery_settings.find_one({"key": "builtin_overrides"}, {"_id": 0})
    return doc.get("overrides", {}) if doc else {}


@api_router.patch("/admin/gallery/builtin/{builtin_id}")
async def update_builtin(builtin_id: str, payload: GalleryUpdate, _: bool = Depends(require_admin)):
    updates = {f"overrides.{builtin_id}.{k}": v.strip() for k, v in payload.model_dump().items() if v is not None}
    if not updates:
        raise HTTPException(status_code=422, detail="Nothing to update")
    await db.gallery_settings.update_one({"key": "builtin_overrides"}, {"$set": updates}, upsert=True)
    doc = await db.gallery_settings.find_one({"key": "builtin_overrides"}, {"_id": 0})
    return doc["overrides"][builtin_id]


@api_router.post("/admin/gallery/builtin/{builtin_id}/hide", response_model=List[str])
async def hide_builtin(builtin_id: str, _: bool = Depends(require_admin)):
    await db.gallery_settings.update_one({"key": "hidden_builtins"}, {"$addToSet": {"ids": builtin_id}}, upsert=True)
    doc = await db.gallery_settings.find_one({"key": "hidden_builtins"}, {"_id": 0})
    return doc["ids"]


@api_router.delete("/admin/gallery/builtin/{builtin_id}/hide", response_model=List[str])
async def restore_builtin(builtin_id: str, _: bool = Depends(require_admin)):
    await db.gallery_settings.update_one({"key": "hidden_builtins"}, {"$pull": {"ids": builtin_id}}, upsert=True)
    doc = await db.gallery_settings.find_one({"key": "hidden_builtins"}, {"_id": 0})
    return doc.get("ids", []) if doc else []


@api_router.get("/gallery/{photo_id}/image")
async def gallery_image(photo_id: str):
    doc = await db.gallery_photos.find_one({"id": photo_id, "is_deleted": False}, {"_id": 0})
    if not doc:
        raise HTTPException(status_code=404, detail="Photo not found")
    data, content_type = await run_in_threadpool(get_object, doc["storage_path"])
    return Response(content=data, media_type=doc.get("content_type") or content_type, headers={"Cache-Control": "public, max-age=86400"})


@api_router.post("/admin/gallery", response_model=GalleryPhoto, status_code=201)
async def upload_gallery_photo(file: UploadFile = File(...), title: str = Form(...), sub: str = Form(""), _: bool = Depends(require_admin)):
    if file.content_type not in ALLOWED_IMAGE_TYPES:
        raise HTTPException(status_code=400, detail="Only JPEG, PNG or WebP images are allowed")
    data = await file.read()
    if len(data) > MAX_IMAGE_BYTES:
        raise HTTPException(status_code=413, detail="Image must be under 10MB")
    if not title.strip():
        raise HTTPException(status_code=422, detail="Title is required")
    ext = {"image/jpeg": "jpg", "image/png": "png", "image/webp": "webp"}[file.content_type]
    photo_id = str(uuid.uuid4())
    path = f"big-rickies/gallery/{photo_id}.{ext}"
    try:
        result = await run_in_threadpool(put_object, path, data, file.content_type)
    except Exception as e:
        logger.error("Storage upload failed: %s", e)
        raise HTTPException(status_code=502, detail="Photo storage is unavailable right now. Please try again.")
    doc = {
        "id": photo_id,
        "storage_path": result["path"],
        "original_filename": file.filename,
        "title": title.strip()[:80],
        "sub": sub.strip()[:160],
        "content_type": file.content_type,
        "size": result.get("size", len(data)),
        "is_deleted": False,
        "created_at": datetime.now(timezone.utc).isoformat(),
    }
    await db.gallery_photos.insert_one(doc)
    doc.pop("_id", None)
    return parse_photo(doc)


@api_router.patch("/admin/gallery/{photo_id}", response_model=GalleryPhoto)
async def update_gallery_photo(photo_id: str, payload: GalleryUpdate, _: bool = Depends(require_admin)):
    updates = {k: v.strip() for k, v in payload.model_dump().items() if v is not None}
    if not updates:
        raise HTTPException(status_code=422, detail="Nothing to update")
    result = await db.gallery_photos.find_one_and_update(
        {"id": photo_id, "is_deleted": False}, {"$set": updates}, projection={"_id": 0}, return_document=True
    )
    if not result:
        raise HTTPException(status_code=404, detail="Photo not found")
    return parse_photo(result)


@api_router.delete("/admin/gallery/{photo_id}", status_code=204)
async def delete_gallery_photo(photo_id: str, _: bool = Depends(require_admin)):
    result = await db.gallery_photos.update_one({"id": photo_id, "is_deleted": False}, {"$set": {"is_deleted": True}})
    if result.matched_count == 0:
        raise HTTPException(status_code=404, detail="Photo not found")


app.include_router(api_router)

app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=os.environ.get('CORS_ORIGINS', '*').split(','),
    allow_methods=["*"],
    allow_headers=["*"],
)

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


@app.on_event("startup")
async def startup_storage():
    try:
        await run_in_threadpool(init_storage)
        logger.info("Object storage initialised")
    except Exception as e:
        logger.error("Object storage init failed: %s", e)


@app.on_event("shutdown")
async def shutdown_db_client():
    client.close()
