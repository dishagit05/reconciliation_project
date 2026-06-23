# Cardless Deposit — Us-on-Us ATM Reconciliation

This repository contains a deterministic, auditable reconciliation engine implemented in Python.

Quick start

- Install requirements (recommended in venv):

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

- Run an EJ⇄Switch checkpoint (example):

```bash
python -m src.recon.checkpoints.ej_vs_switch --config src/recon/configs/ej_vs_switch.yml --run-date 2026-06-22 --output tmp_out
```

Outputs

- `summary_{checkpoint}_{run_date}.csv` — aggregated counts per classification.
- `breaks_{checkpoint}_{run_date}.csv` — fixed-schema break rows with `audit_id` and `break_id` and `source_pointers` JSON when applicable.
- `execution_{audit_id}.json` — run metadata with `audit_id`, `checkpoint`, and `created_at`.

Dashboard

You can generate a simple static dashboard from the produced CSVs:

```bash
python -m src.recon.dashboard --summary tmp_out/summary_ej-switch_2026-06-22.csv --breaks tmp_out/breaks_ej-switch_2026-06-22.csv --out tmp_out/dashboard_ej-switch_2026-06-22.html
```

The dashboard is a portable static HTML file that shows summary cards and a sampled table of breaks.

Top-level CLI

You can run all checkpoints in sequence and optionally generate dashboards for each using the top-level CLI:

```bash
# run all checkpoints and generate dashboards
python -m src.recon.cli run-all --run-date 2026-06-22 --output-dir tmp_out --generate-dashboards
```

Dashboards will be written to `tmp_out/dashboard_{checkpoint}_{run_date}.html` when `--generate-dashboards` is enabled.

Constitution

See `.specify/memory/constitution.md` for governance and invariants (idempotency, deterministic break ids, no silent rounding of amounts).
