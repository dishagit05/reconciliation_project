import time
from src.recon.engine import ReconChecker
from pathlib import Path

FIXTURES_DIR = Path(__file__).resolve().parents[2] / 'specs' / '001-cardless-us-on-us-recon' / 'fixtures'


def test_ej_vs_switch_performance(tmp_path):
    checker = ReconChecker('ej-switch')
    file_a = str(FIXTURES_DIR / 'ej.csv')
    file_b = str(FIXTURES_DIR / 'switch.csv')
    out = tmp_path
    start = time.perf_counter()
    res = checker.run(file_a, file_b, run_date='2026-06-22', output_dir=str(out))
    elapsed = time.perf_counter() - start
    # Expect the fixture run to complete quickly; threshold is generous
    assert elapsed < 10.0, f"Performance regression: took {elapsed:.2f}s"
    assert 'audit_id' in res
    assert res['breaks_count'] >= 0
