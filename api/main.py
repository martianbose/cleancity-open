from datetime import datetime, timezone
import hashlib
import io
import os
import time
import uuid
from fastapi import FastAPI, File, Form, HTTPException, Request, UploadFile
from fastapi.staticfiles import StaticFiles
from PIL import Image, ImageOps

app = FastAPI(title="CleanCity Open API", version="1.0.0")

UPLOAD_DIR = os.getenv("UPLOAD_DIR", "uploads")
os.makedirs(UPLOAD_DIR, exist_ok=True)
app.mount("/uploads", StaticFiles(directory=UPLOAD_DIR), name="uploads")

RATE_LIMIT_MAX = 5
RATE_LIMIT_WINDOW_SEC = 3600
_rate_buckets: dict[str, list[float]] = {}
_reports_memory: list[dict] = []


def hash_actor(raw_key: str) -> str:
    day_salt = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    return hashlib.sha256(f"{day_salt}:{raw_key}".encode()).hexdigest()


def check_rate_limit(actor_hash: str) -> None:
    now = time.time()
    recent = [t for t in _rate_buckets.get(actor_hash, []) if now - t < RATE_LIMIT_WINDOW_SEC]
    if len(recent) >= RATE_LIMIT_MAX:
        raise HTTPException(status_code=429, detail="Rate limit exceeded for anonymous reports.")
    recent.append(now)
    _rate_buckets[actor_hash] = recent


def sanitize_image_to_webp(raw_bytes: bytes, max_dim: int = 1280) -> bytes:
    if len(raw_bytes) > 5 * 1024 * 1024:
        raise HTTPException(status_code=413, detail="Image exceeds 5 MB limit.")
    try:
        with Image.open(io.BytesIO(raw_bytes)) as img:
            if img.format not in {"JPEG", "PNG", "WEBP"}:
                raise HTTPException(status_code=415, detail="Unsupported image format.")
            img = ImageOps.exif_transpose(img).convert("RGB")
            img.thumbnail((max_dim, max_dim), Image.Resampling.LANCZOS)
            out = io.BytesIO()
            img.save(out, format="WEBP", quality=75, method=6)
            return out.getvalue()
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(status_code=400, detail="Invalid image file.") from exc


@app.get("/health")
def health() -> dict:
    return {"status": "ok", "schema_version": "1.0.0"}


@app.get("/api/v1/reports")
def list_reports() -> dict:
    return {"type": "FeatureCollection", "features": _reports_memory}


@app.post("/api/v1/reports", status_code=201)
async def create_report(
    request: Request,
    module: str = Form(...),
    category: str = Form(...),
    severity: str = Form(...),
    lon: float = Form(...),
    lat: float = Form(...),
    description: str = Form(""),
    source: str = Form("web_anonymous"),
    photo: UploadFile | None = File(None),
) -> dict:
    if module not in {"drainage", "public_toilet"}:
        raise HTTPException(status_code=422, detail="Invalid module.")
    if severity not in {"low", "medium", "high", "critical"}:
        raise HTTPException(status_code=422, detail="Invalid severity.")

    client_ip = request.client.host if request.client else "unknown"
    check_rate_limit(hash_actor(client_ip))

    media_url = None
    exif_stripped = False
    report_id = f"rep_{uuid.uuid4().hex[:10]}"

    if photo is not None:
        clean_webp = sanitize_image_to_webp(await photo.read())
        filename = f"{report_id}.webp"
        with open(os.path.join(UPLOAD_DIR, filename), "wb") as f:
            f.write(clean_webp)
        media_url = f"/uploads/{filename}"
        exif_stripped = True

    now_iso = datetime.now(timezone.utc).isoformat()
    feature = {
        "type": "Feature",
        "id": report_id,
        "geometry": {"type": "Point", "coordinates": [lon, lat]},
        "properties": {
            "schema_version": "1.0.0",
            "module": module,
            "category": category,
            "severity": severity,
            "status": "reported",
            "description": description[:500],
            "media_url": media_url,
            "media_exif_stripped": exif_stripped,
            "duplicate_cluster_id": None,
            "source": source,
            "confirmations": 1,
            "created_at": now_iso,
            "updated_at": now_iso,
            "metadata": {},
        },
    }
    _reports_memory.append(feature)
    return feature


@app.post("/webhooks/telegram")
async def telegram_webhook(payload: dict) -> dict:
    message = payload.get("message") or payload.get("edited_message") or {}
    chat_id = (message.get("chat") or {}).get("id")
    if chat_id is None:
        return {"ok": True, "ignored": True}
    check_rate_limit(hash_actor(f"tg:{chat_id}"))
    location = message.get("location")
    if not location:
        return {"ok": True, "reply": "Send a location pin to log a drainage or public toilet report."}
    now_iso = datetime.now(timezone.utc).isoformat()
    report_id = f"rep_{uuid.uuid4().hex[:10]}"
    feature = {
        "type": "Feature",
        "id": report_id,
        "geometry": {"type": "Point", "coordinates": [location["longitude"], location["latitude"]]},
        "properties": {
            "schema_version": "1.0.0",
            "module": "drainage",
            "category": "telegram_pin",
            "severity": "medium",
            "status": "reported",
            "description": (message.get("caption") or message.get("text") or "")[:500],
            "media_url": None,
            "media_exif_stripped": True,
            "duplicate_cluster_id": None,
            "source": "telegram_bot",
            "confirmations": 1,
            "created_at": now_iso,
            "updated_at": now_iso,
            "metadata": {},
        },
    }
    _reports_memory.append(feature)
    return {"ok": True, "report_id": report_id}
