# Cloudinary Campaign Uploader

Internal tool for the onsite merchandising team to automate uploading sale campaign creative images to Cloudinary.

## Problem

The merchandising team manages sale campaigns across 5 markets (US, AU, SG, UK, CA). For every campaign, they manually download creative images from Canto (internal asset management), then upload them one-by-one to Cloudinary through the web dashboard, organize into folders, and copy each URL into the CMS. A BAU sale takes 2-3 hours. A peak sale with 4 phases (early access, regular, upsize, dash) takes 4x that.

## Solution

This tool automates the Cloudinary upload step:
- Batch upload images to Cloudinary with proper folder organization
- Auto-generate URLs for all configured image variants (hero banner, mobile, thumbnail, etc.)
- Export results as CSV ready to paste into the CMS
- Support multi-market campaigns in a single operation

## Tech stack

- **Backend**: FastAPI (Python), Cloudinary SDK
- **Frontend**: Single-page HTML/CSS/JS (no build tools)

## Quick start

```bash
cd backend
cp ../.env.example ../.env    # fill in your Cloudinary credentials
pip install -r requirements.txt
uvicorn main:app --reload     # -> http://localhost:8000 (serves the web UI)
```

## API endpoints

| Method | Path | Description |
|--------|------|-------------|
| GET | `/health` | Health check |
| POST | `/upload` | Upload images for a campaign (multipart form) |
| GET | `/config` | Get current touchpoint/variant configuration |
| POST | `/export-csv` | Export upload results as CSV download |

## Configuration

Image variants and folder structure are defined in `backend/touchpoint_config.json`. The team can modify dimensions and add new variants without code changes.

## Folder structure in Cloudinary

Images are organized as: `campaigns/{market}/{campaign}/{phase}/`

For example: `campaigns/US/may_sale/regular/hero.jpg`
