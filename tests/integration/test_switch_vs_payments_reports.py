import os
import csv

from src.recon.checkpoints.switch_vs_payments import run_checkpoint


def test_switch_vs_payments_reports_schema(fixtures_dir, tmp_output_dir, run_date):
    cfg = os.path.abspath(os.path.join('src', 'recon', 'configs', 'switch_vs_payments.yml'))
    res = run_checkpoint(cfg, run_date, tmp_output_dir)

    breaks_csv = os.path.join(tmp_output_dir, f'breaks_switch-payments_{run_date}.csv')
    assert os.path.exists(breaks_csv)

    with open(breaks_csv, newline='', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        fieldnames = reader.fieldnames or []

    expected = [
        'break_id', 'audit_id', 'checkpoint', 'classification', 'reason_code',
        'transaction_id', 'source_file', 'source_row', 'amount_source_a', 'amount_source_b',
        'status_source_a', 'status_source_b', 'source_pointers', 'created_at'
    ]

    assert fieldnames == expected
