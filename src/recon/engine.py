import uuid
from datetime import datetime, timezone
from .utils import get_logger
from typing import List, Tuple

from .loader import load_csv
from .matcher import match_by_transaction_id, fallback_match, build_fallback_key
from .classifier import classify_pair, classify_unmatched
from .reporter import generate_break_id, write_breaks_csv, write_summary_csv, write_execution_log, build_break_entry


class ReconChecker:
    def __init__(self, checkpoint: str, window_seconds: int = 120):
        self.checkpoint = checkpoint
        self.window_seconds = window_seconds

    def run(self, file_a: str, file_b: str, run_date: str, output_dir: str) -> dict:
        # load
        a_recs, a_errors = load_csv(file_a)
        b_recs, b_errors = load_csv(file_b)

        audit_id = str(uuid.uuid4())
        created_at = datetime.now(timezone.utc).isoformat()
        logger = get_logger()
        logger.info(f"run.start checkpoint=%s audit_id=%s file_a=%s file_b=%s run_date=%s", self.checkpoint, audit_id, file_a, file_b, run_date)

        # primary matches by transaction_id
        amap, bmap = match_by_transaction_id(a_recs, b_recs)

        breaks = []
        summary_counts = {}

        # Handle transaction_id matches
        matched_ids = set(amap.keys()) & set(bmap.keys())
        for txid in matched_ids:
            a_list = amap[txid]
            b_list = bmap[txid]
            # Duplicate detection: if either side has multiple records for same txid, emit Duplicate break
            if len(a_list) > 1 or len(b_list) > 1:
                match_key = txid
                break_id = generate_break_id(self.checkpoint, match_key, run_date)
                # build source_pointers including all duplicate rows from both sources
                pointers = []
                for r in a_list:
                    pointers.append({'transaction_id': r.transaction_id, 'source_file': r.source_file, 'source_row': r.source_row})
                for r in b_list:
                    pointers.append({'transaction_id': r.transaction_id, 'source_file': r.source_file, 'source_row': r.source_row})
                entry = build_break_entry(
                    break_id=break_id,
                    audit_id=audit_id,
                    checkpoint=self.checkpoint,
                    classification='Duplicate',
                    reason_code='DUPLICATE',
                    transaction_id=txid,
                    source_pointers=pointers,
                    created_at=created_at,
                )
                breaks.append(entry)
                summary_counts['Duplicate'] = summary_counts.get('Duplicate', 0) + 1
            else:
                a = a_list[0]
                b = b_list[0]
                classification, reason = classify_pair(a, b)
                match_key = txid
                break_id = generate_break_id(self.checkpoint, match_key, run_date)
                entry = build_break_entry(
                    break_id=break_id,
                    audit_id=audit_id,
                    checkpoint=self.checkpoint,
                    classification=classification,
                    reason_code=reason,
                    transaction_id=txid,
                    source_file=a.source_file,
                    source_row=a.source_row,
                    amount_source_a=(f"{a.amount:.2f}" if a.amount is not None else ''),
                    amount_source_b=(f"{b.amount:.2f}" if b.amount is not None else ''),
                    status_source_a=a.status,
                    status_source_b=b.status,
                    created_at=created_at,
                )
                breaks.append(entry)
                summary_counts[classification] = summary_counts.get(classification, 0) + 1

        # Fallback matching for unmatched
        # Build lists of unmatched by excluding transaction_id matched records
        matched_a = {id(r) for tx in matched_ids for r in amap[tx]}
        matched_b = {id(r) for tx in matched_ids for r in bmap[tx]}
        remaining_a = [r for r in a_recs if id(r) not in matched_a]
        remaining_b = [r for r in b_recs if id(r) not in matched_b]

        matched_pairs, ambiguous_pairs, unmatched_a, unmatched_b = fallback_match(remaining_a, remaining_b, self.window_seconds)

        for a, b in matched_pairs:
            classification, reason = classify_pair(a, b)
            match_key = a.transaction_id or build_fallback_key(a)
            break_id = generate_break_id(self.checkpoint, match_key, run_date)
            entry = build_break_entry(
                break_id=break_id,
                audit_id=audit_id,
                checkpoint=self.checkpoint,
                classification=classification,
                reason_code=reason,
                transaction_id=a.transaction_id,
                source_file=a.source_file,
                source_row=a.source_row,
                amount_source_a=(f"{a.amount:.2f}" if a.amount is not None else ''),
                amount_source_b=(f"{b.amount:.2f}" if b.amount is not None else ''),
                status_source_a=a.status,
                status_source_b=b.status,
                created_at=created_at,
            )
            breaks.append(entry)
            summary_counts[classification] = summary_counts.get(classification, 0) + 1

        for a, candidates in ambiguous_pairs:
            match_key = a.transaction_id or build_fallback_key(a)
            break_id = generate_break_id(self.checkpoint, match_key, run_date)
            # include all candidate pointers for analyst
            candidate_pointers = []
            for c in candidates:
                candidate_pointers.append({'transaction_id': c.transaction_id, 'source_file': c.source_file, 'source_row': c.source_row})
            entry = build_break_entry(
                break_id=break_id,
                audit_id=audit_id,
                checkpoint=self.checkpoint,
                classification='Ambiguous',
                reason_code='AMBIGUOUS',
                transaction_id=a.transaction_id,
                source_file=a.source_file,
                source_row=a.source_row,
                amount_source_a=(f"{a.amount:.2f}" if a.amount is not None else ''),
                amount_source_b='',
                status_source_a=a.status,
                status_source_b='',
                source_pointers=candidate_pointers,
                created_at=created_at,
            )
            breaks.append(entry)
            summary_counts['Ambiguous'] = summary_counts.get('Ambiguous', 0) + 1

        # Unmatched A -> Missing in Source B
        for a in unmatched_a:
            classification, reason = classify_unmatched(a_present=True, b_present=False)
            match_key = a.transaction_id or build_fallback_key(a)
            break_id = generate_break_id(self.checkpoint, match_key, run_date)
            entry = build_break_entry(
                break_id=break_id,
                audit_id=audit_id,
                checkpoint=self.checkpoint,
                classification=classification,
                reason_code=reason,
                transaction_id=a.transaction_id,
                source_file=a.source_file,
                source_row=a.source_row,
                amount_source_a=(f"{a.amount:.2f}" if a.amount is not None else ''),
                amount_source_b='',
                status_source_a=a.status,
                status_source_b='',
                created_at=created_at,
            )
            breaks.append(entry)
            summary_counts[classification] = summary_counts.get(classification, 0) + 1

        # Unmatched B -> Missing in Source A
        for b in unmatched_b:
            classification, reason = classify_unmatched(a_present=False, b_present=True)
            match_key = b.transaction_id or build_fallback_key(b)
            break_id = generate_break_id(self.checkpoint, match_key, run_date)
            entry = build_break_entry(
                break_id=break_id,
                audit_id=audit_id,
                checkpoint=self.checkpoint,
                classification=classification,
                reason_code=reason,
                transaction_id=b.transaction_id,
                source_file=b.source_file,
                source_row=b.source_row,
                amount_source_a='',
                amount_source_b=(f"{b.amount:.2f}" if b.amount is not None else ''),
                status_source_a='',
                status_source_b=b.status,
                created_at=created_at,
            )
            breaks.append(entry)
            summary_counts[classification] = summary_counts.get(classification, 0) + 1

        # emit outputs
        summary_rows = []
        for classification, count in summary_counts.items():
            summary_rows.append({
                'audit_id': audit_id,
                'date': run_date,
                'checkpoint': self.checkpoint,
                'classification': classification,
                'count': count,
            })

        # Write files
        summary_path = f"{output_dir}/summary_{self.checkpoint}_{run_date}.csv"
        breaks_path = f"{output_dir}/breaks_{self.checkpoint}_{run_date}.csv"
        log_path = f"{output_dir}/execution_{audit_id}.json"

        write_summary_csv(summary_path, summary_rows)
        write_breaks_csv(breaks_path, breaks)
        write_execution_log(log_path, {'audit_id': audit_id, 'checkpoint': self.checkpoint, 'created_at': created_at})
        logger.info("run.complete checkpoint=%s audit_id=%s breaks=%d summary_rows=%d", self.checkpoint, audit_id, len(breaks), len(summary_rows))

        return {'audit_id': audit_id, 'summary': summary_rows, 'breaks_count': len(breaks)}
