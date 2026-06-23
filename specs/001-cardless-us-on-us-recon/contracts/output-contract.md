# Output Contracts

This contract describes the CSV outputs produced by the reconciliation runner.

## Summary CSV (per checkpoint)

Fields:
- `audit_id` (string)
- `date` (YYYY-MM-DD)
- `checkpoint` (string)
- `classification` (string)
- `count` (int)

Example row:

```
123e4567-e89b-12d3-a456-426614174000,2026-06-22,EJ_vs_Switch,Amount Mismatch,5
```

## Breaks CSV (detailed)

Fields (minimum):
- `break_id`
- `audit_id`
- `checkpoint`
- `classification`
- `reason_code`
- `transaction_id` (nullable)
- `source_file`
- `source_row`
- `amount_source_a` (nullable)
- `amount_source_b` (nullable)
- `status_source_a`
- `status_source_b`
- `created_at`

Consumers must expect CSV-formatted rows and use `audit_id` to correlate with execution logs.
