import os
import pytest


@pytest.fixture(scope='session')
def fixtures_dir():
    repo_root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
    specs_dir = os.path.join(repo_root, 'specs', '001-cardless-us-on-us-recon', 'fixtures')
    return specs_dir


@pytest.fixture
def run_date():
    # use a stable run date string for deterministic break_id generation
    return '2026-06-22'


@pytest.fixture
def tmp_output_dir(tmp_path):
    d = tmp_path / "out"
    d.mkdir()
    return str(d)
