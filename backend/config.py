import os
import json
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

CLOUDINARY_CLOUD_NAME = os.getenv("CLOUDINARY_CLOUD_NAME")
CLOUDINARY_API_KEY = os.getenv("CLOUDINARY_API_KEY")
CLOUDINARY_API_SECRET = os.getenv("CLOUDINARY_API_SECRET")

TOUCHPOINT_CONFIG_PATH = Path(__file__).parent / "touchpoint_config.json"


def load_touchpoint_config() -> dict:
    with open(TOUCHPOINT_CONFIG_PATH) as f:
        return json.load(f)
