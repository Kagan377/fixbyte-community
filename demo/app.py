"""Public preview: only synthetic orders, no real accounts or personal-data forms."""
import hashlib
import io
import os
import secrets
from datetime import datetime, timedelta, timezone
from functools import lru_cache
from pathlib import Path
from urllib.parse import urlsplit

import qrcode
from fastapi import FastAPI, HTTPException, Request, Response
from fastapi.responses import FileResponse, JSONResponse
from pymongo import MongoClient, ReturnDocument
from pymongo.errors import PyMongoError
from pydantic import BaseModel, Field
from fixbyte_community.service_status import decorate, transitions

app = FastAPI(title="FixByte Community Preview", docs_url=None, redoc_url=None, openapi_url=None)
WEB = Path(__file__).with_name("web")
COOKIE = "__Host-fixbyte_preview"
STATUSES = [{"name": x, "order": i} for i, x in enumerate((
    "Teslim alındı", "İnceleniyor", "Müşteri onayı bekleniyor", "Parça bekleniyor",
    "Onarım devam ediyor", "Test ediliyor", "Teslime hazır", "Teslim edildi", "İptal edildi"
))]
SAMPLES = (
    ("FXB-001", "Örnek müşteri A", "Lenovo IdeaPad 5", "Görüntü gelmiyor", "Müşteri onayı bekleniyor", 1850),
    ("FXB-002", "Örnek müşteri B", "ASUS ROG Strix", "Yük altında kapanıyor", "Onarım devam ediyor", 900),
    ("FXB-003", "Örnek müşteri C", "iPhone 13", "Ekran onarımı", "Parça bekleniyor", 3200),
    ("FXB-004", "Örnek müşteri D", "Masaüstü PC", "Depolama değişimi", "Teslime hazır", 1500),
    ("FXB-005", "Örnek müşteri E", "HP Pavilion", "Şarj sorunu", "Teslim edildi", 750),
)

def now():
    return datetime.now(timezone.utc)

def digest(value):
    return hashlib.sha256(value.encode()).hexdigest()

def origin():
    value = os.environ.get("PUBLIC_APP_URL", "").rstrip("/")
    parts = urlsplit(value)
    if parts.scheme != "https" or not parts.hostname or parts.username or parts.path or parts.query or parts.fragment:
        raise HTTPException(503, "PUBLIC_APP_URL must be the HTTPS service origin.")
    return value

@lru_cache
def database():
    if os.getenv("DB_NAME") != "fixbyte_community":
        raise RuntimeError("The preview requires the dedicated fixbyte_community database")
    client = MongoClient(os.environ["MONGO_URL"], serverSelectionTimeoutMS=5000, connectTimeoutMS=5000, socketTimeoutMS=5000, maxPoolSize=10)
    return client["fixbyte_community"]

@lru_cache
def ensure_indexes():
    db = database()
    db.preview_sessions.create_index("expires", expireAfterSeconds=0)
    db.preview_sessions.create_index("orders.code")
    db.preview_limits.create_index("expires", expireAfterSeconds=0)

def enabled():
    if os.getenv("FIXBYTE_ENABLE_DEMO", "").lower() != "true":
        raise HTTPException(503, "Demo is disabled.")

def guard(request):
    enabled()
    if request.headers.get("x-fixbyte-demo") != "1":
        raise HTTPException(403, "Invalid demo request.")
    if request.headers.get("origin") != origin():
        raise HTTPException(403, "Invalid request origin.")

def make_orders():
    return [{"id": ref, "customer": customer, "device": device, "issue": issue, "status": status,
             "price": price, "delivered": status == "Teslim edildi", "status_version": 0,
             "code": secrets.token_urlsafe(24)}
            for ref, customer, device, issue, status, price in SAMPLES]

def view(order):
    return {**decorate(order, STATUSES), "paid": order.get("paid", order["price"] if order.get("delivered") else 0), "quote": order.get("quote", "approved" if order.get("delivered") else "pending"), "transitions": transitions(order, STATUSES) if order["status"] not in ("Onarılamadı", "İptal edildi") else []}

def current(request):
    enabled()
    token = request.cookies.get(COOKIE, "")
    if not token or len(token) > 100:
        raise HTTPException(401, "Demo oturumu bulunamadı.")
    doc = database().preview_sessions.find_one({"_id": digest(token), "expires": {"$gt": now()}})
    if not doc:
        raise HTTPException(401, "Demo oturumu sona erdi.")
    return doc

def present(doc):
    return {"orders": [view(o) for o in doc["orders"]], "expires": doc["expires"].isoformat() + "Z" if doc["expires"].tzinfo is None else doc["expires"].isoformat()}

@app.middleware("http")
async def security_headers(request, call_next):
    response = await call_next(request)
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["Referrer-Policy"] = "no-referrer"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["Content-Security-Policy"] = "default-src 'self'; script-src 'self'; style-src 'self'; img-src 'self' data:; connect-src 'self'; frame-ancestors 'none'; base-uri 'none'; form-action 'none'"
    response.headers["Cache-Control"] = "no-store"
    return response

@app.exception_handler(PyMongoError)
async def db_error(request, error):
    return JSONResponse(status_code=503, content={"detail": "Demo veritabanına geçici olarak ulaşılamıyor."})

@app.get("/api/health")
def health():
    try:
        enabled()
        database().command("ping")
        ensure_indexes()
        return {"status": "ok", "mode": "workflow-preview"}
    except (PyMongoError, RuntimeError, KeyError, HTTPException):
        return JSONResponse(status_code=503, content={"status": "unavailable"})

@app.get("/")
@app.get("/takip/{code}")
def page(code: str = ""):
    return FileResponse(WEB / "index.html")

@app.get("/demo.js")
def javascript():
    return FileResponse(WEB / "demo.js", media_type="text/javascript")

@app.get("/demo.css")
def css():
    return FileResponse(WEB / "demo.css", media_type="text/css")

@app.get("/api/demo")
def get_demo(request: Request):
    return present(current(request))

@app.post("/api/demo/start")
def start(request: Request, response: Response):
    guard(request)
    ensure_indexes()
    # Resume the existing isolated session instead of allocating repeatedly.
    try:
        return present(current(request))
    except HTTPException as e:
        if e.status_code != 401:
            raise
    db = database()
    timestamp = now()
    # Bound total allocations even if clients rotate cookies or addresses.
    bucket = timestamp.strftime("%Y-%m-%d")
    counter = db.preview_limits.find_one_and_update(
        {"_id": bucket}, {"$inc": {"n": 1}, "$setOnInsert": {"expires": timestamp + timedelta(days=2)}},
        upsert=True, return_document=ReturnDocument.AFTER)
    if counter["n"] > 200:
        raise HTTPException(429, "Günlük demo kotası doldu. Daha sonra tekrar deneyin.")
    token = secrets.token_urlsafe(32)
    doc = {"_id": digest(token), "expires": timestamp + timedelta(minutes=45), "orders": make_orders(), "updates": 0}
    db.preview_sessions.insert_one(doc)
    response.set_cookie(COOKIE, token, secure=True, httponly=True, samesite="strict", path="/", max_age=2700)
    return present(doc)

class StatusUpdate(BaseModel):
    status: str = Field(max_length=60)
    version: int = Field(ge=0, le=60)

@app.post("/api/demo/orders/{order_id}/status")
def update(order_id: str, payload: StatusUpdate, request: Request):
    guard(request)
    doc = current(request)
    order = next((o for o in doc["orders"] if o["id"] == order_id), None)
    if order is None:
        raise HTTPException(404, "Kayıt bulunamadı.")
    if order["status"] in ("Onarılamadı", "İptal edildi") or payload.status not in transitions(order, STATUSES):
        raise HTTPException(400, "Bu durum seçilemez.")
    result = database().preview_sessions.find_one_and_update(
        {"_id": doc["_id"], "expires": {"$gt": now()}, "updates": {"$lt": 60},
         "orders": {"$elemMatch": {"id": order_id, "status_version": payload.version, "delivered": False}}},
        {"$set": {"orders.$.status": payload.status}, "$inc": {"orders.$.status_version": 1, "updates": 1}},
        return_document=ReturnDocument.AFTER)
    if result is None:
        raise HTTPException(409, "Kayıt değişti veya demo işlem kotası doldu. Sayfayı yenileyin.")
    return present(result)


# Fixed catalog: demo visitors cannot submit names, phone numbers or free-text notes.
CATALOG = (
    ("Lenovo ThinkPad", "Batarya değişimi", 1450),
    ("Samsung Galaxy", "Ekran onarımı", 2600),
    ("Masaüstü PC", "SSD yükseltme", 1900),
    ("ASUS VivoBook", "Fan ve bakım", 850),
    ("iPad", "Şarj soketi onarımı", 1200),
)
CUSTOMERS = tuple("Örnek müşteri " + c for c in "ABCDEFG")

class NewOrder(BaseModel):
    customer: int = Field(ge=0, le=6)
    device: int = Field(ge=0, le=4)

@app.post("/api/demo/orders")
def new_order(payload: NewOrder, request: Request):
    guard(request)
    doc = current(request)
    device, issue, price = CATALOG[payload.device]
    item = {"id": "FXB-" + secrets.token_hex(4).upper(), "customer": CUSTOMERS[payload.customer],
            "device": device, "issue": issue, "price": price, "paid": 0, "quote": "pending",
            "status": "Teslim alındı", "delivered": False, "status_version": 0,
            "code": secrets.token_urlsafe(24)}
    result = database().preview_sessions.find_one_and_update(
        {"_id": doc["_id"], "expires": {"$gt": now()}, "updates": {"$lt": 60},
         "orders.14": {"$exists": False}},
        {"$push": {"orders": item}, "$inc": {"updates": 1}}, return_document=ReturnDocument.AFTER)
    if result is None:
        raise HTTPException(409, "Demo kayıt veya işlem sınırına ulaşıldı.")
    return present(result)

class OrderAction(BaseModel):
    action: str = Field(max_length=20)
    version: int = Field(ge=0, le=60)
    amount: int = Field(default=0, ge=0, le=100000)

@app.post("/api/demo/orders/{order_id}/action")
def order_action(order_id: str, payload: OrderAction, request: Request):
    guard(request)
    doc = current(request)
    order = next((o for o in doc["orders"] if o["id"] == order_id), None)
    if not order:
        raise HTTPException(404, "Kayıt bulunamadı.")
    if order.get("delivered") or order["status"] in ("Onarılamadı", "İptal edildi"):
        raise HTTPException(400, "Kapalı kayıt değiştirilemez.")
    fields = {}
    if payload.action == "quote":
        if payload.amount < 1 or payload.amount < order.get("paid", 0):
            raise HTTPException(400, "Geçersiz teklif tutarı.")
        fields = {"price": payload.amount, "quote": "pending"}
    elif payload.action in ("approve", "reject"):
        fields = {"quote": "approved" if payload.action == "approve" else "rejected"}
    elif payload.action == "payment":
        paid = order.get("paid", 0)
        if payload.amount < 1 or paid + payload.amount > order["price"]:
            raise HTTPException(400, "Tahsilat kalan tutarı aşamaz.")
        fields = {"paid": paid + payload.amount}
    elif payload.action == "deliver":
        if order["status"] != "Teslime hazır":
            raise HTTPException(400, "Önce servis durumunu teslime hazır olarak işaretleyin.")
        fields = {"status": "Teslim edildi", "delivered": True}
    else:
        raise HTTPException(400, "Geçersiz demo işlemi.")
    result = database().preview_sessions.find_one_and_update(
        {"_id": doc["_id"], "expires": {"$gt": now()}, "updates": {"$lt": 60},
         "orders": {"$elemMatch": {"id": order_id, "status_version": payload.version, "delivered": False}}},
        {"$set": {"orders.$." + k: v for k, v in fields.items()},
         "$inc": {"orders.$.status_version": 1, "updates": 1}},
        return_document=ReturnDocument.AFTER)
    if result is None:
        raise HTTPException(409, "Kayıt değişti veya işlem sınırı doldu. Sayfayı yenileyin.")
    return present(result)

def tracking_order(code):
    enabled()
    if len(code) != 32:
        raise HTTPException(404, "Takip kaydı bulunamadı.")
    doc = database().preview_sessions.find_one({"orders.code": code, "expires": {"$gt": now()}})
    if not doc:
        raise HTTPException(404, "Takip kaydı bulunamadı veya demo süresi doldu.")
    o = next(o for o in doc["orders"] if o["code"] == code)
    decorated = view(o)
    # Intentionally omit customer, price, session and internal fields.
    return {k: decorated[k] for k in ("id", "device", "status_label", "progress", "status_group")}

@app.get("/api/demo/track/{code}")
def track(code: str):
    return tracking_order(code)

@app.get("/api/demo/track/{code}/qr")
def qr(code: str):
    tracking_order(code)
    data = io.BytesIO()
    qrcode.make(origin() + "/takip/" + code).save(data, format="PNG")
    return Response(data.getvalue(), media_type="image/png")
