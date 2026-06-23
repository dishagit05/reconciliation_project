import os

from src.recon.checkpoints.switch_vs_payments import run_checkpoint


def test_switch_vs_payments_checkpoint(fixtures_dir, tmp_output_dir, run_date):
    cfg = os.path.abspath(os.path.join('src', 'recon', 'configs', 'switch_vs_payments.yml'))
    res = run_checkpoint(cfg, run_date, tmp_output_dir)
    summary = {r['classification']: int(r['count']) for r in res['summary']}

    # Expected counts (based on fixtures and previous assertions)
    assert summary.get('Matched', 0) == 2
    assert summary.get('Amount Mismatch', 0) == 1
    assert summary.get('Status Mismatch', 0) == 1
    assert summary.get('Missing in Source B', 0) == 4
    assert summary.get('Missing in Source A', 0) == 2
