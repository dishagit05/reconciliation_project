import os

from src.recon.checkpoints.payments_vs_fps import run_checkpoint


def test_payments_vs_fps_checkpoint(fixtures_dir, tmp_output_dir, run_date):
    cfg = os.path.abspath(os.path.join('src', 'recon', 'configs', 'payments_vs_fps.yml'))
    res = run_checkpoint(cfg, run_date, tmp_output_dir)
    summary = {r['classification']: int(r['count']) for r in res['summary']}

    # Expected counts based on fixtures
    assert summary.get('Status Mismatch', 0) == 4
    assert summary.get('Amount Mismatch', 0) == 1
    assert summary.get('Missing in Source B', 0) == 1
