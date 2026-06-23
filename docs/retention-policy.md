Retention Policy

- Breaks CSV and summary CSV files: retain for 90 days by default.
- Execution logs (`execution_{audit_id}.json`): retain indefinitely or archive externally per organisation policy.
- Recommend offloading CSVs to central archive (S3/Blob) and track retention via lifecycle rules.

This document is informational; implement retention via scheduled job or storage lifecycle rules in your infra.
