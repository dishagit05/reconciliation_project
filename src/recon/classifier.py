from typing import Tuple, List
from .models import TransactionRecord


def classify_pair(a: TransactionRecord, b: TransactionRecord) -> Tuple[str, str]:
    """Return (classification, reason_code) for a paired record.

    classification in: Matched, Amount Mismatch, Status Mismatch, Parse Error
    Status values are canonicalized: COMPLETED/SUCCESS/SETTLED -> "Completed" before comparison.
    """
    # If either parse error exists, classify as Parse Error
    if a.parse_error or b.parse_error:
        return "Parse Error", "PARSE_ERROR"

    if a.amount != b.amount:
        return "Amount Mismatch", "AMOUNT_MISMATCH"

    # Canonicalize statuses per research decision
    def canonical_status(s: str) -> str:
        if s is None:
            return ''
        s_up = s.strip().upper()
        if s_up in {"COMPLETED", "SUCCESS", "SETTLED"}:
            return "Completed"
        return s

    sa = canonical_status(a.status)
    sb = canonical_status(b.status)
    if sa != sb:
        return "Status Mismatch", "STATUS_MISMATCH"

    return "Matched", "MATCHED"


def classify_unmatched(a_present: bool, b_present: bool) -> Tuple[str, str]:
    """Return classification and reason code for unmatched presence.

    Used by engine to generate Missing in Source A/B entries.
    """
    if a_present and not b_present:
        return "Missing in Source B", "MISSING_IN_B"
    if b_present and not a_present:
        return "Missing in Source A", "MISSING_IN_A"
    return "Ambiguous", "AMBIGUOUS"
