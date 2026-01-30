import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "analytics.db"
TARGET_DOMAIN = "visaonchainanalytics.com"
TARGET_QUERY = f'"{TARGET_DOMAIN}"'

# Collection settings
REQUEST_TIMEOUT = 15
MIN_DELAY = 2.0
MAX_DELAY = 5.0

# CORS
FRONTEND_ORIGIN = os.getenv("FRONTEND_ORIGIN", "http://localhost:5173")
