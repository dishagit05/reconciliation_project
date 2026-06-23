# data-model.md

## Entities

### TransactionRecord

- `transaction_id` (string | nullable): unique transaction reference when present
- `atm_id` (string): ATM identifier
- `amount` (decimal): transaction amount represented as a decimal with exactly two fractional digits (e.g., 100.00)
- `status` (string): source-specific status
- `timestamp` (ISO-8601 string): event timestamp
- `source_file` (string): origin CSV filename
- `source_row` (int): 1-based row index in the source CSV

Validation rules:
- `amount` must be parseable as decimal; malformed amounts become parse breaks.
- `timestamp` must be parseable; malformed timestamps become parse breaks.

### BreakEntry

- `break_id` (string): stable identifier for the break
- `audit_id` (string): execution identifier for the run
- `checkpoint` (string): e.g., `EJ_vs_Switch`
- `classification` (enum): `Matched`, `Amount Mismatch`, `Status Mismatch`, `Missing in Source A`, `Missing in Source B`, `Duplicate`, `Ambiguous`, `Parse Error`
- `reason_code` (string): short code describing why the break occurred
- `source_pointers` (array): list of `{transaction_id, source_file, source_row}` objects
- `created_at` (ISO-8601): time when break was emitted

Deterministic `break_id` derivation:

- `break_id` MUST be computed deterministically by the reporter from the tuple: (`checkpoint`, `match_key`, `run_date`).
- `match_key` is `transaction_id` when present; otherwise it is the canonical fallback key derived from `atm_id`, `amount` (formatted to exactly two fractional digits), and `timestamp` normalized to UTC (e.g., `ATM-03|10.00|2026-06-22T10:15:02Z`).
- The reporter MUST canonicalize fields before hashing: trim whitespace, lowercase ids only if agreed upon, format `amount` with two decimals, and convert timestamps to ISO-8601 UTC.
- The `break_id` SHOULD be produced as a hex-encoded SHA256 digest of the canonical string `{checkpoint}|{match_key}|{run_date}` to ensure stability across reruns and portability across languages.

Rationale: Deterministic `break_id` enables idempotent reruns and stable references for investigators and downstream systems; it must not be a random UUID per run.

Storage model:
- Breaks and summaries are emitted as CSVs with the fields above. The reporter will also write a JSON log entry per run keyed by `audit_id` for debugging.
