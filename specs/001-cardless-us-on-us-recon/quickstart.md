# quickstart.md

## Quickstart — Run reconciliation locally against fixtures

Prerequisites:

- Python 3.10+
- Install dependencies: `pip install -r requirements.txt` (project to provide requirements)

Run the daily CLI for the example date using included fixtures:

```bash
python -m src.recon.cli run --start 2026-06-22 --end 2026-06-22 --input-dir specs/001-cardless-us-on-us-recon/fixtures --output-dir ./outputs
```

Expected outputs in `./outputs`:

- `summary_EJ_vs_Switch_2026-06-22.csv` — counts by classification
- `breaks_EJ_vs_Switch_2026-06-22.csv` — detailed break list with source pointers
- similar files for `Switch_vs_Payments` and `Payments_vs_FPS`
- execution log containing `audit_id` for the run

Verification steps:

1. Open the break CSVs and verify the intentionally injected mismatches are present.
2. Re-run the same command and assert no duplicate breaks are produced (idempotency).
