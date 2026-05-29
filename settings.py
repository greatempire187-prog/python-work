from pathlib import Path

# Basic runtime defaults
ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data"
REPORTS_DIR = ROOT / "reports"
LOGS_DIR = ROOT / "logs"

WORKERS = 4
SUMMARY_PATH = REPORTS_DIR / "summary.json"
FRAUD_PATH = REPORTS_DIR / "fraud.json"
LOG_FILE = LOGS_DIR / "errors.log"

# Tweakable thresholds
FRAUD = {
    "failed_within_hour": 3,
    "rapid_seconds": 2,
}
import json
from pathlib import Path


def load_config(path: str = None):
    default = {
        "date_format": "%Y-%m-%dT%H:%M:%S",
        "timezone": "UTC",
        "log_file": "logs/analyzer.log",
        "max_workers": 4,
    }
    if not path:
        return default
    p = Path(path)
    if not p.exists():
        return default
    with p.open("r", encoding="utf8") as fh:
        return json.load(fh)
