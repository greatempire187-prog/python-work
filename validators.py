from datetime import datetime
from typing import Optional
import logging

logger = logging.getLogger(__name__)


VALID_TYPES = {"deposit", "withdrawal", "transfer"}


def parse_amount(val: str) -> Optional[float]:
    """Parse amount and treat zero/negative as invalid."""
    if val is None:
        return None
    try:
        a = float(val)
        if a <= 0:
            logger.debug("Non-positive amount: %s", val)
            return None
        return a
    except Exception:
        logger.debug("Failed to parse amount: %s", val)
        return None


def parse_timestamp(val: str) -> Optional[datetime]:
    # Accept ISO-like timestamps (be permissive)
    if not val:
        return None
    try:
        # local import to keep startup light
        from dateutil import parser

        return parser.isoparse(val)
    except Exception:
        # Fallback: try stdlib parsing for common ISO formats
        try:
            v = val
            if v.endswith("Z"):
                v = v[:-1] + "+00:00"
            return datetime.fromisoformat(v)
        except Exception:
            logger.debug("Bad timestamp: %s", val)
            return None


def validate_row(row: dict) -> bool:
    """Quick validation pass — used to skip obviously bad rows."""
    if not row:
        return False
    if "transaction_id" not in row or not row["transaction_id"].strip():
        return False
    ttype = row.get("transaction_type", "").strip().lower()
    if ttype not in VALID_TYPES:
        logger.debug("Invalid transaction_type [%s] in row %s", ttype, row.get("transaction_id"))
        return False
    if parse_amount(row.get("amount")) is None:
        return False
    if parse_timestamp(row.get("timestamp")) is None:
        return False
    return True
