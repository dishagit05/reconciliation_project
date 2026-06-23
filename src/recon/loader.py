from typing import List, Tuple
import csv
from decimal import Decimal
from .models import TransactionRecord
from .utils import parse_amount, parse_timestamp


def load_csv(path: str) -> Tuple[List[TransactionRecord], List[dict]]:
    """Load CSV and return TransactionRecord list and list of parse errors.

    Returns (records, parse_errors)
    """
    records = []
    errors = []
    with open(path, newline='', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for i, row in enumerate(reader, start=2):
            # row numbers: header is row 1, data starts at 2
            txid = row.get('transaction_id') or None
            atm = row.get('atm_id')
            amt_raw = row.get('amount')
            status = row.get('status') or ''
            ts = row.get('timestamp') or ''
            parse_err = None
            amt = None
            try:
                if amt_raw is None or amt_raw == '':
                    raise ValueError('missing amount')
                amt = parse_amount(amt_raw)
            except Exception as e:
                parse_err = f'amount_parse_error:{e}'

            try:
                # validate timestamp format
                _ = parse_timestamp(ts)
            except Exception as e:
                parse_err = (parse_err + ';' if parse_err else '') + f'timestamp_parse_error:{e}'

            rec = TransactionRecord(
                transaction_id=txid,
                atm_id=atm,
                amount=amt,
                status=status,
                timestamp=ts,
                source_file=path,
                source_row=i,
                parse_error=parse_err,
            )
            records.append(rec)
            if parse_err:
                errors.append({'row': i, 'error': parse_err, 'row_data': row})
    return records, errors
