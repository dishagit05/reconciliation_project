import os
from collections import defaultdict

from src.recon.engine import ReconChecker


def _summary_to_dict(summary_rows):
    d = {r['classification']: int(r['count']) for r in summary_rows}
    return d


def test_ej_vs_switch(fixtures_dir, tmp_output_dir, run_date):
    ej = os.path.join(fixtures_dir, 'ej.csv')
    switch = os.path.join(fixtures_dir, 'switch.csv')
    rc = ReconChecker(checkpoint='ej-switch')
    result = rc.run(ej, switch, run_date, tmp_output_dir)
    summary = _summary_to_dict(result['summary'])

    # Expected counts derived from fixtures and matching rules
    assert summary.get('Status Mismatch', 0) == 3
    assert summary.get('Amount Mismatch', 0) == 1
    assert summary.get('Missing in Source B', 0) == 1
    assert summary.get('Missing in Source A', 0) == 2
    assert summary.get('Duplicate', 0) == 1
    assert summary.get('Parse Error', 0) == 1
    assert summary.get('Ambiguous', 0) == 1


def test_switch_vs_payments(fixtures_dir, tmp_output_dir, run_date):
    switch = os.path.join(fixtures_dir, 'switch.csv')
    payments = os.path.join(fixtures_dir, 'payments.csv')
    rc = ReconChecker(checkpoint='switch-payments')
    result = rc.run(switch, payments, run_date, tmp_output_dir)
    summary = _summary_to_dict(result['summary'])

    assert summary.get('Matched', 0) == 2
    assert summary.get('Amount Mismatch', 0) == 1
    assert summary.get('Status Mismatch', 0) == 1
    assert summary.get('Missing in Source B', 0) == 4
    assert summary.get('Missing in Source A', 0) == 2


def test_payments_vs_fps(fixtures_dir, tmp_output_dir, run_date):
    payments = os.path.join(fixtures_dir, 'payments.csv')
    fps = os.path.join(fixtures_dir, 'fps.csv')
    rc = ReconChecker(checkpoint='payments-fps')
    result = rc.run(payments, fps, run_date, tmp_output_dir)
    summary = _summary_to_dict(result['summary'])

    assert summary.get('Status Mismatch', 0) == 4
    assert summary.get('Amount Mismatch', 0) == 1
    assert summary.get('Missing in Source B', 0) == 1
