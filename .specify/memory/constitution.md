<!--
Sync Impact Report

Version change: none → 1.0.0

Modified principles:
- [PRINCIPLE_1_NAME] placeholder → No Silent Failures (NON-NEGOTIABLE)
- [PRINCIPLE_2_NAME] placeholder → Full Traceability (NON-NEGOTIABLE)
- [PRINCIPLE_3_NAME] placeholder → Idempotent Reruns
- [PRINCIPLE_4_NAME] placeholder → Deterministic Rule-Based Matching
- [PRINCIPLE_5_NAME] placeholder → Source‑Agnostic Core & Test With Real‑Shape Data

Added sections:
- Technical Stack & Compliance
- Development Workflow & Quality Gates

Removed sections:
- none

Templates requiring updates:
- .specify/templates/plan-template.md — ⚠ pending (ensure Constitution Check references concrete audit gates and tech stack)
- .specify/templates/spec-template.md — ⚠ pending (align required sections for traceability fields and test data requirements)
- .specify/templates/tasks-template.md — ⚠ pending (ensure task categories include reconciliation/audit tasks)

Follow-up TODOs:
- Insert automated constitution checks into CI to enforce "No Silent Failures" and traceability fields are present.
- Update plan/spec/tasks templates to include mandatory fields: `transaction_id`, `source_file`, `source_row`, `audit_id`.
- Review retention and access controls for produced reconciliation reports and audit logs.
-->

# Financial Reconciliation System Constitution

## Core Principles

### No Silent Failures (NON-NEGOTIABLE)
Every record that cannot be parsed, matched, or classified MUST be recorded as an explicit break event and surfaced to operators. Records MUST never be dropped, ignored, or implicitly corrected without producing a documented break that includes the original source reference and reason code.

### Full Traceability (NON-NEGOTIABLE)
Every reconciliation result MUST be traceable to the exact source records that produced it: include at minimum `transaction_id`, `source_file`, and `source_row` (or equivalent). Reports and break lists MUST embed these source pointers and an immutable audit identifier for later lookup.

### Idempotent Reruns
Reconciliation executions for the same input set and date range MUST produce identical outputs. The engine MUST prevent duplicate/multiple counting by using stable keys and explicit de-duplication logic; replays or late-arriving records MUST be handled via well-defined correction flows that preserve historical audit trails.

### Deterministic Rule-Based Matching
All matching logic MUST be rule-based, deterministic, and fully describable in text and tests. Ambiguous matches or near-matches MUST be flagged for human review and MUST NOT be auto-resolved without explicit operator approval and a documented rationale.

### Source‑Agnostic Core & Test With Real‑Shape Data
The reconciliation core MUST be decoupled from ingestion mechanisms so it can accept CSVs, feeds, or other inputs without changing matching logic. Tests and test fixtures MUST use realistic, "real-shape" data including missing records, amount mismatches, duplicates, malformed rows, and late arrivals to validate correctness and auditability.

## Technical Stack & Compliance
The reference implementation uses Python (3.10+), with `pandas` for core data handling and `pytest` for tests. Output reports MUST be produced as CSV (for downstream archival) and accompanied by a console/log summary. Logging MUST be structured and include an immutable audit identifier on every record. Sensitive data handling, retention, and access controls MUST follow organizational compliance policies (encrypt at rest, restrict access to audit logs).

## Development Workflow & Quality Gates
- Tests using realistic fixtures are REQUIRED for any behavior change; unit, integration, and end-to-end tests MUST cover break handling and idempotency.
- CI gates MUST include: linting, unit tests, integration tests with representative datasets, and a Constitution Check that validates traceability fields are present in outputs.
- Matching rule changes are treated as a breaking governance action: they MUST be documented, reviewed, and accompanied by migration/patch scripts and approval from the reconciliation owners.

## Governance
Amendments to this constitution are handled via pull request and documented rationale. Changes that add or remove principles, or materially change governance, constitute a MAJOR version bump; additions of principles or material expansions are MINOR; wording clarifications or non‑semantic improvements are PATCH.

Amendment procedure:
- Open a PR against the repository containing this constitution.
- Document the proposed change, backward-compatibility impact, and migration plan.
- At least two maintainers or the designated governance board MUST approve the change before merging.
- After merge, the `CONSTITUTION_VERSION` and `LAST_AMENDED_DATE` MUST be updated in this file.

Compliance review:
- Teams MUST run the automated Constitution Check during CI; failures MUST block merges.
- Critical incidents related to reconciliation (e.g., silent failures, audit gaps) MUST trigger a governance review and may force a constitution amendment.

**Version**: 1.0.0 | **Ratified**: 2026-06-23 | **Last Amended**: 2026-06-23

