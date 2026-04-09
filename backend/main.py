import logging
import tempfile
from pathlib import Path

from fastapi import FastAPI, File, Form, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse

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
            dest = tmp_dir / image.filename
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
        # Clean up temp files
        for p in saved_paths:
            p.unlink(missing_ok=True)
        tmp_dir.rmdir()
