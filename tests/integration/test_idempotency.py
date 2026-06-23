import os
import csv

from src.recon.engine import ReconChecker


def _read_break_ids(csv_path):
    ids = []
    with open(csv_path, newline='', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for r in reader:
            ids.append(r['break_id'])
    return ids


def test_idempotency(fixtures_dir, tmp_output_dir, run_date, tmp_path):
    ej = os.path.join(fixtures_dir, 'ej.csv')
    switch = os.path.join(fixtures_dir, 'switch.csv')
    rc = ReconChecker(checkpoint='ej-switch')

    out1 = tmp_path / 'run1'
    out2 = tmp_path / 'run2'
    out1.mkdir()
    out2.mkdir()

    rc.run(ej, switch, run_date, str(out1))
    rc.run(ej, switch, run_date, str(out2))

    csv1 = os.path.join(str(out1), f'breaks_ej-switch_{run_date}.csv')
    csv2 = os.path.join(str(out2), f'breaks_ej-switch_{run_date}.csv')

    ids1 = _read_break_ids(csv1)
    ids2 = _read_break_ids(csv2)

    assert set(ids1) == set(ids2)
    # Ensure no duplicates within a single run
    assert len(ids1) == len(set(ids1))
