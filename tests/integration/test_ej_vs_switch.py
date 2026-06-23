import os

from src.recon.checkpoints.ej_vs_switch import run_checkpoint


def test_ej_vs_switch_checkpoint(fixtures_dir, tmp_output_dir, run_date):
    cfg = os.path.abspath(os.path.join('src', 'recon', 'configs', 'ej_vs_switch.yml'))
    res = run_checkpoint(cfg, run_date, tmp_output_dir)
    summary = {r['classification']: int(r['count']) for r in res['summary']}

    # Expected per earlier integration assertions
    assert summary.get('Status Mismatch', 0) == 3
    assert summary.get('Amount Mismatch', 0) == 1
    assert summary.get('Missing in Source B', 0) == 1
    assert summary.get('Missing in Source A', 0) == 2
    assert summary.get('Duplicate', 0) == 1
    assert summary.get('Parse Error', 0) == 1
    assert summary.get('Ambiguous', 0) == 1
