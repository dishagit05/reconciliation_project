import tempfile
from src.recon.checkpoints.ej_vs_switch import run_checkpoint
from pathlib import Path


def test_checkpoint_generates_dashboard(tmp_path):
    fixtures = Path('specs/001-cardless-us-on-us-recon/fixtures')
    cfg = Path('src/recon/configs/ej_vs_switch.yml')
    out = tmp_path / 'out'
    out.mkdir()
    res = run_checkpoint(str(cfg), run_date='2026-06-22', output_dir=str(out), generate_dashboard=True)
    assert 'dashboard' in res
    dashboard_path = Path(res['dashboard'])
    assert dashboard_path.exists()
    assert dashboard_path.suffix == '.html'
