
import logging
import os
import sys
from pathlib import Path


if getattr(sys, "frozen", False):
    # Installed Windows application
    app_data = Path(
        os.environ.get(
            "LOCALAPPDATA",
            str(Path.home() / "AppData" / "Local")
        )
    )

    LOG_DIR = app_data / "FinSight" / "Logs"

else:
    # Development environment
    LOG_DIR = Path(__file__).resolve().parent.parent / "logs"


LOG_DIR.mkdir(parents=True, exist_ok=True)

LOG_FILE = LOG_DIR / "finsight.log"

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
    handlers=[
        logging.FileHandler(LOG_FILE, encoding="utf-8"),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger("FinSight")
