from fastapi import FastAPI, APIRouter, HTTPException, Header, Depends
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


def require_admin(x_admin_passcode: str = Header(default="")):
    if x_admin_passcode != ADMIN_PASSCODE:
        raise HTTPException(status_code=401, detail="Invalid passcode")
    return True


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


@app.on_event("shutdown")
async def shutdown_db_client():
    client.close()
