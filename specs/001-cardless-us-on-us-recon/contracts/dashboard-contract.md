# Dashboard Input Contract

This contract defines the minimum CSV inputs required to generate the reconciliation dashboard.

## Summary CSV (required)
- Filename pattern: `summary_{checkpoint}_{run_date}.csv`
- Required columns:
  - `audit_id` (string)
  - `date` (YYYY-MM-DD)
  - `checkpoint` (string)
  - `classification` (string)
  - `count` (integer)

## Breaks CSV (required)
- Filename pattern: `breaks_{checkpoint}_{run_date}.csv`
- Required columns (subset used by dashboard):
  - `break_id` (string)
  - `audit_id` (string)
  - `checkpoint` (string)
  - `classification` (string)
  - `reason_code` (string)
  - `transaction_id` (string, optional)
  - `source_pointers` (JSON string, optional) — when present it must be a JSON array of objects with keys: `transaction_id`, `source_file`, `source_row`

## Rendering guidance
- Dashboard may display only a sampled subset of breaks; however the `source_pointers` field must be preserved verbatim to support traceability.
- If `source_pointers` is missing or malformed, dashboard should surface that gracefully (show empty or a parse error indicator) and not fail.
