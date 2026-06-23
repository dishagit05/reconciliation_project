# Dashboard Specification

Purpose

Provide a portable, auditable dashboard for reconciliation runs that helps analysts and stakeholders quickly assess reconciliation health and inspect representative break rows.

Inputs

- `summary_{checkpoint}_{run_date}.csv` — aggregated counts per classification (produced by the reporter)
- `breaks_{checkpoint}_{run_date}.csv` — fixed-schema break rows including `audit_id`, `break_id`, `classification`, `reason_code`, `transaction_id`, and `source_pointers` (JSON encoded) for traceability

Outputs

- Portable static HTML file containing:
  - Summary cards showing counts per classification (Matched, Amount Mismatch, Status Mismatch, Duplicate, Ambiguous, Missing in A, Missing in B, Parse Error)
  - A sampled table of breaks (configurable sample size) including `break_id`, `classification`, `reason_code`, `transaction_id`, `audit_id`, and `source_pointers` (JSON string) for analyst drill-down
  - Run metadata (checkpoint, run_date, audit_id)

Acceptance criteria

- Dashboard must be generatable from existing CSV outputs without requiring additional services.
- The sample of breaks must include `source_pointers` to support traceability back to source files and rows.
- Dashboard must be readable offline (no external CDN dependencies).
- Dashboard generation should be scriptable and optionally invokable from checkpoint wrapper (opt-in).

Security & retention

- Dashboard files are treated as derivative artifacts of reconciliation reports and inherit the same retention policy (see `docs/retention-policy.md`).
- Do not embed secrets or PII in the dashboard; `source_pointers` should not contain sensitive data beyond file path and row numbers.

Notes

- Future enhancement: interactive exploration (filtering, pagination) via a small web-app (Dash/Flask) — out of scope for initial static dashboard.
