import csv
import io
import logging
import shutil
import tempfile
from pathlib import Path

from fastapi import FastAPI, File, Form, Request, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse, StreamingResponse

from config import load_touchpoint_config
from uploader import CampaignUploader

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s — %(message)s",
)

FRONTEND_DIR = Path(__file__).parent.parent / "frontend"

app = FastAPI(title="Cloudinary Campaign Uploader")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
def serve_frontend():
    return FileResponse(FRONTEND_DIR / "index.html")


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/config")
def get_config():
    return load_touchpoint_config()


@app.post("/upload")
async def upload_images(
    images: list[UploadFile] = File(...),
    campaign_name: str = Form(...),
    markets: str = Form(...),
    phase: str = Form(...),
):
    market_list = [m.strip() for m in markets.split(",") if m.strip()]

    # Write uploaded files to a temp directory so Cloudinary SDK can read them
    tmp_dir = Path(tempfile.mkdtemp())
    saved_paths: list[Path] = []
    try:
        for image in images:
            # Sanitise filename: strip directory components to prevent path traversal
            safe_name = Path(image.filename or "upload").name
            dest = tmp_dir / safe_name
            dest.write_bytes(await image.read())
            saved_paths.append(dest)

        uploader = CampaignUploader()
        results = uploader.upload_all_markets(
            image_paths=[str(p) for p in saved_paths],
            campaign_name=campaign_name,
            markets=market_list,
            phase=phase,
        )
        return JSONResponse(content=results)
    except Exception as exc:
        logging.getLogger(__name__).error("Upload failed", exc_info=True)
        return JSONResponse(
            status_code=500,
            content={"error": str(exc)},
        )
    finally:
        shutil.rmtree(tmp_dir, ignore_errors=True)


@app.post("/export-csv")
async def export_csv(request: Request):
    """Accept upload results as JSON and return a CSV file download."""
    try:
        results = await request.json()
    except Exception:
        return JSONResponse(status_code=400, content={"error": "Invalid JSON body"})

    if not isinstance(results, list):
        return JSONResponse(status_code=400, content={"error": "Expected a JSON array"})

    fieldnames = [
        "original_filename",
        "variant_name",
        "cloudinary_url",
        "market",
        "campaign",
        "phase",
        "uploaded_at",
    ]
    output = io.StringIO()
    writer = csv.DictWriter(output, fieldnames=fieldnames)
    writer.writeheader()
    for row in results:
        writer.writerow({k: row.get(k, "") for k in fieldnames})

    output.seek(0)
    return StreamingResponse(
        iter([output.getvalue()]),
        media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=campaign_urls.csv"},
    )
