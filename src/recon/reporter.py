import csv
import json
from datetime import datetime
from typing import List, Dict, Any
import hashlib

from .models import BreakEntry


def canonicalize_match_key(checkpoint: str, match_key: str, run_date: str) -> str:
    # Build canonical string
    s = f"{checkpoint}|{match_key}|{run_date}"
    return s


def generate_break_id(checkpoint: str, match_key: str, run_date: str) -> str:
    s = canonicalize_match_key(checkpoint, match_key, run_date)
    h = hashlib.sha256(s.encode('utf-8')).hexdigest()
    return h


def build_break_entry(
    break_id: str,
    audit_id: str,
    checkpoint: str,
    classification: str,
    reason_code: str,
    transaction_id: str = '',
    source_file: str = '',
    source_row: int | None = None,
    amount_source_a: str = '',
    amount_source_b: str = '',
    status_source_a: str = '',
    status_source_b: str = '',
    source_pointers: List[Dict[str, Any]] | None = None,
    created_at: str | None = None,
) -> Dict[str, Any]:
    # Normalize types and ensure a fixed schema for CSV output
    if source_row is None:
        source_row_val = ''
    else:
        source_row_val = source_row
    sp = json.dumps(source_pointers, default=str) if source_pointers else ''
    return {
        'break_id': break_id,
        'audit_id': audit_id,
        'checkpoint': checkpoint,
        'classification': classification,
        'reason_code': reason_code,
        'transaction_id': transaction_id or '',
        'source_file': source_file or '',
        'source_row': source_row_val,
        'amount_source_a': amount_source_a or '',
        'amount_source_b': amount_source_b or '',
        'status_source_a': status_source_a or '',
        'status_source_b': status_source_b or '',
        'source_pointers': sp,
        'created_at': created_at or '',
    }


def write_summary_csv(path: str, rows: List[Dict[str, Any]]):
    fieldnames = ["audit_id", "date", "checkpoint", "classification", "count"]
    with open(path, 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for r in rows:
            writer.writerow(r)


def write_breaks_csv(path: str, breaks: List[Dict[str, Any]]):
    # Use a fixed schema so mixed break types can coexist in one report
    fieldnames = [
        'break_id',
        'audit_id',
        'checkpoint',
        'classification',
        'reason_code',
        'transaction_id',
        'source_file',
        'source_row',
        'amount_source_a',
        'amount_source_b',
        'status_source_a',
        'status_source_b',
        'source_pointers',
        'created_at',
    ]
    with open(path, 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for b in breaks:
            row = {k: b.get(k, '') for k in fieldnames}
            writer.writerow(row)


def write_execution_log(path: str, audit_entry: Dict[str, Any]):
    with open(path, 'w', encoding='utf-8') as f:
        json.dump(audit_entry, f, default=str)
