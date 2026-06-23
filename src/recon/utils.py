from decimal import Decimal, InvalidOperation
from datetime import datetime, timezone
import logging
from typing import Optional


def parse_amount(amount_str: str) -> Decimal:
    """Parse amount and ensure exactly two fractional digits.

    Raises ValueError if malformed or not two fractional digits.
    """
    if amount_str is None:
        raise ValueError("amount is None")
    try:
        dec = Decimal(amount_str)
    except (InvalidOperation, TypeError):
        raise ValueError(f"invalid amount: {amount_str}")
    # Reject if more than two fractional digits are present (no rounding)
    exp = dec.as_tuple().exponent
    if exp < -2:
        raise ValueError(f"amount has more than two fractional digits: {amount_str}")
    # Normalize to two fractional digits for storage/consistency
    quantized = dec.quantize(Decimal("0.01"))
    s = f"{quantized:.2f}"
    return Decimal(s)


def parse_timestamp(ts: str) -> datetime:
    """Parse ISO-8601-like timestamp and return timezone-aware UTC datetime.

    Raises ValueError on parse failure.
    """
    if ts is None or ts == "":
        raise ValueError("timestamp is missing")
    # Use fromisoformat where possible; fallback to dateutil if available
    try:
        # Python 3.11 accepts 'Z' in fromisoformat? use replace for safety
        if ts.endswith('Z'):
            ts = ts.replace('Z', '+00:00')
        dt = datetime.fromisoformat(ts)
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        else:
            dt = dt.astimezone(timezone.utc)
        return dt
    except Exception:
        # last resort: try dateutil
        try:
            from dateutil import parser

            dt = parser.isoparse(ts)
            if dt.tzinfo is None:
                dt = dt.replace(tzinfo=timezone.utc)
            else:
                dt = dt.astimezone(timezone.utc)
            return dt
        except Exception:
            raise ValueError(f"invalid timestamp: {ts}")


def get_logger(name: str = "recon") -> logging.Logger:
    """Return a configured structured logger for the recon package."""
    logger = logging.getLogger(name)
    if logger.handlers:
        return logger
    logger.setLevel(logging.INFO)
    handler = logging.StreamHandler()
    fmt = "%(asctime)s %(levelname)s %(name)s %(message)s"
    handler.setFormatter(logging.Formatter(fmt))
    logger.addHandler(handler)
    return logger
