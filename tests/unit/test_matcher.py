from src.recon.matcher import fallback_match
from src.recon.models import TransactionRecord
from decimal import Decimal


def make_rec(txid, atm, amount, ts, row=2, source='f'):
    return TransactionRecord(transaction_id=txid, atm_id=atm, amount=Decimal(amount) if amount is not None else None, status='COMPLETED', timestamp=ts, source_file=source, source_row=row)


def test_fallback_match_single():
    a = [make_rec(None, 'ATM-03', '10.00', '2026-06-22T10:15:01Z')]
    b = [make_rec(None, 'ATM-03', '10.00', '2026-06-22T10:15:02Z')]
    matched, ambiguous, ua, ub = fallback_match(a, b, window_seconds=120)
    assert len(matched) == 1
    assert not ambiguous
