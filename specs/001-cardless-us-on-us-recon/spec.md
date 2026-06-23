 # Feature Specification: Cardless Deposit — Us on Us ATM Reconciliation

 **Feature Branch**: `001-cardless-us-on-us-recon`

 **Created**: 2026-06-23

 **Status**: Draft

 **Input**: User description: "Build a reconciliation capability for the Cardless Deposit – Us on Us ATM flow, covering three sequential checkpoints..."

 ## User Scenarios & Testing *(mandatory)*

 ### Primary User: Back-office Operations Analyst (Priority: P1)

 The analyst runs a daily batch over a date range (e.g., yesterday) and reviews a per-checkpoint summary and detailed break listings to investigate unmatched or discrepant transactions.

 Independent Test: Run the daily job against the provided mock CSV fixtures and verify that all intentionally injected mismatches (amount, status, missing records, duplicates) are flagged and appear in the break listing.

 Acceptance Scenarios (Representative):

 1. Given transaction records present in both EJ and Transaction Switch with the same `transaction_id`, When amounts and statuses are identical, Then the checkpoint reports `Matched`.
 2. Given transaction records present in both sources but the amounts differ, Then the checkpoint reports `Amount Mismatch` and includes both source rows in the break listing.
 3. Given a transaction present in Source A but absent in Source B, Then the checkpoint reports `Missing in Source B` with source pointers.
 4. Given duplicate records for the same `transaction_id` in a source, Then the checkpoint reports `Duplicate` and lists duplicate rows for operator review.
 5. Given no `transaction_id` match, When ATM ID, amount, and timestamp fall within the fallback matching rules, Then the records are matched by fallback and classified accordingly.

 ### Edge Cases (must be tested)

 - Late-arriving records: a transaction appears in Source B after the daily run—ensure reruns are idempotent and produce correct corrections (no double-counting).
 - Malformed rows (missing fields, non-numeric amounts) must be recorded as breaks with parse error reason codes.
 - Ambiguous fallback matches (multiple candidate rows within the timestamp window) must be flagged as `Ambiguous` and surfaced for human review.

 ## Requirements *(mandatory)*

 ### Functional Requirements

 - **FR-001**: The system MUST accept CSV inputs per source with schema: `transaction_id, atm_id, amount, status, timestamp`.
 - **FR-002**: The system MUST run as a daily batch over a provided date range and produce per-day checkpoint results.
 - **FR-003**: The system MUST output both per-checkpoint summaries (aggregates) and detailed break listings (CSV) for investigation.
 - **FR-004**: The system MUST log structured audit entries for every reconciliation action including an immutable `audit_id`.
 - **FR-005**: The system MUST persist reconciliation outputs in CSV for archival and provide console/log summaries.

 ### Reconciliation & Audit Requirements

 - **RA-001**: All reconciliation outputs MUST include `transaction_id`, `source_file`, `source_row`, and `audit_id` as top-level fields for traceability.
 - **RA-002**: The system MUST produce an explicit break list for unmatched/ambiguous/malformed records; each break entry MUST include a reason code and the original source pointer.
 - **RA-003**: Reconciliation logic MUST be idempotent for the same input set and date range; the design MUST explain de-duplication keys and replay behavior.
 - **RA-004**: Matching rules MUST be documented and deterministic; ambiguous cases MUST be enumerated and flagged for human review.
 - **RA-005**: Tests MUST include realistic fixtures that cover missing records, duplicates, amount mismatches, malformed rows, and late arrivals.

 ## Checkpoints (three sequential)

 1. EJ vs Transaction Switch — compare authorised amount recorded in ATM EJ against the completed amount in the Transaction Switch.
 2. Transaction Switch vs Payments System — compare completed amount in Transaction Switch against processed amount in Payments System.
 3. Payments System vs Financial Processing System (FPS) — compare Payments System processed amount against FPS processed amount.

 For each checkpoint:

 - Primary match: `transaction_id` equality.
 - Fallback match: `atm_id` + `amount` + `timestamp` window (see NEEDS CLARIFICATION Q1).
 - Classification: `Matched`, `Amount Mismatch`, `Status Mismatch`, `Missing in Source A`, `Missing in Source B`, `Duplicate`, `Ambiguous`.
 - Output: per-checkpoint summary (counts by classification) and detailed break CSV with source pointers and reason codes.

 ## Success Criteria *(mandatory)*

 - **SC-001**: For the provided mock dataset, 100% of injected mismatches are present in the break listings.
 - **SC-002**: Re-running the reconciliation job over the same date range is idempotent (no duplicate matches or duplicate breaks).
 - **SC-003**: Every break entry contains `transaction_id` (if present), `source_file`, `source_row`, `audit_id`, and a reason code.
 - **SC-004**: The daily summary generation completes within a practical window for back-office use: < 15 minutes for up to 10,000 transactions per checkpoint per day on a local developer machine (single process). [Assumption: dataset size modest]

 ## Key Entities

 - `TransactionRecord`: fields — `transaction_id`, `atm_id`, `amount` (decimal, exactly two fractional digits, e.g., 100.00), `status`, `timestamp`, `source_file`, `source_row`.
 - `BreakEntry`: fields — `break_id`, `audit_id`, `checkpoint`, `classification`, `reason_code`, `source_pointers` (list), `created_at`.

 ## Assumptions

 - CSV inputs are delivered per source per day and use ISO-8601 timestamps.
 - Amounts are represented as decimal numbers with exactly two fractional digits (e.g., 100.00). Exact matching is required.
 - Status vocabulary may differ between systems; mapping rules should be provided or clarified (NEEDS CLARIFICATION Q3).

 ## Testing & Fixtures

 - Include mock CSV fixtures for each source containing matched rows, amount mismatches, status mismatches, missing records, duplicates, malformed rows, and late arrivals (in `/specs/001-cardless-us-on-us-recon/fixtures`).
 - Provide pytest integration tests that run the reconciliation pipeline against fixtures and assert expected classifications, and idempotency on re-runs.

 ## Operations

 - Run as a CLI daily batch: `recon run --start 2026-06-22 --end 2026-06-22 --output-dir ./outputs`.
 - Outputs: `summary_<checkpoint>_<date>.csv`, `breaks_<checkpoint>_<date>.csv`, and an execution log containing `audit_id`.

## Clarifications

1. Q1 — Fallback timestamp window: Accepted default of 2 minutes (±120 seconds) for matching by `atm_id` + `amount` + `timestamp` when `transaction_id` is missing.
2. Q2 — Amount tolerance: Exact match required; zero tolerance (no rounding allowance). Amounts must match exactly.
3. Q3 — Status mapping: Treat `COMPLETED`, `SUCCESS`, and `SETTLED` as equivalent canonical `Completed`. All other status values are compared by literal string equality; non-equivalent values are classified as `Status Mismatch`.

These clarifications were accepted on 2026-06-23 and have been applied to matching and classification rules in this spec.

 ## Deliverables

 - `spec.md` (this file)
 - `checklists/requirements.md` (quality checklist)
 - `fixtures/*.csv` (mock input data)
 - Minimal `recon` runner (not in scope of spec) to be implemented in Python using pandas.
