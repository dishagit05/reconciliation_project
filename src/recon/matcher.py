from typing import List, Tuple, Dict, Any
from collections import defaultdict
from datetime import timedelta
from .models import TransactionRecord
from .utils import parse_timestamp


def build_fallback_key(rec: TransactionRecord) -> str:
    # canonicalize amount as string with two decimals; timestamp normalized to UTC ISO
    amt = rec.amount
    ts = rec.timestamp
    if amt is not None:
        try:
            amt_str = f"{amt:.2f}"
        except Exception:
            amt_str = str(amt)
    else:
        amt_str = 'NONE'
    key = f"{rec.atm_id}|{amt_str}|{ts}"
    return key


def match_by_transaction_id(a: List[TransactionRecord], b: List[TransactionRecord]) -> Tuple[Dict[str, List[TransactionRecord]], Dict[str, List[TransactionRecord]]]:
    amap = defaultdict(list)
    bmap = defaultdict(list)
    for r in a:
        if r.transaction_id:
            amap[r.transaction_id].append(r)
    for r in b:
        if r.transaction_id:
            bmap[r.transaction_id].append(r)
    return amap, bmap


def fallback_match(a: List[TransactionRecord], b: List[TransactionRecord], window_seconds: int = 120):
    """Attempt fallback matching by atm_id + amount + timestamp window.

    Returns matched pairs, ambiguous lists, and unmatched.
    """
    # Index b by atm_id -> list
    b_index = defaultdict(list)
    for r in b:
        b_index[r.atm_id].append(r)

    matched = []
    ambiguous = []
    unmatched_a = []
    used_b = set()
    for ra in a:
        candidates = []
        try:
            ta = parse_timestamp(ra.timestamp)
        except Exception:
            unmatched_a.append(ra)
            continue
        for rb in b_index.get(ra.atm_id, []):
            if ra.amount is None or rb.amount is None:
                continue
            if ra.amount != rb.amount:
                continue
            try:
                tb = parse_timestamp(rb.timestamp)
            except Exception:
                continue
            delta = abs((ta - tb).total_seconds())
            if delta <= window_seconds:
                candidates.append(rb)
        if len(candidates) == 1:
            matched.append((ra, candidates[0]))
            used_b.add(id(candidates[0]))
        elif len(candidates) > 1:
            ambiguous.append((ra, candidates))
        else:
            unmatched_a.append(ra)

    # find unmatched_b
    unmatched_b = [rb for rb in b if id(rb) not in used_b]
    return matched, ambiguous, unmatched_a, unmatched_b
