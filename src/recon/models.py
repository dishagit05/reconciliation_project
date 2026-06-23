from dataclasses import dataclass, field
from decimal import Decimal
from typing import Optional, List, Dict, Any


@dataclass
class TransactionRecord:
    transaction_id: Optional[str]
    atm_id: str
    # Amount MUST be a Decimal (not float) with two fractional digits where present
    amount: Optional[Decimal]
    status: str
    timestamp: str
    source_file: str
    source_row: int
    parse_error: Optional[str] = None


@dataclass
class BreakEntry:
    break_id: str
    audit_id: str
    checkpoint: str
    classification: str
    reason_code: str
    source_pointers: List[Dict[str, Any]]
    created_at: str
