# Implementation Plan: Cardless Deposit — Us on Us ATM Reconciliation

**Branch**: `001-cardless-us-on-us-recon` | **Date**: 2026-06-23 | **Spec**: [spec.md](spec.md)

**Input**: Feature specification from `/specs/001-cardless-us-on-us-recon/spec.md`

**Note**: This plan follows the Constitution (Python + pandas + pytest), and implements a single reusable `ReconChecker` engine driven by per-checkpoint configuration. CLI, loaders, classifier, and reporter are separate modules for testability.

## Summary

Implement a deterministic, auditable reconciliation engine in Python that processes CSV inputs from four sources (EJ, Transaction Switch, Payments System, FPS) and runs three sequential checkpoints (EJ⇄Switch, Switch⇄Payments, Payments⇄FPS). The engine matches by `transaction_id` with a deterministic fallback (atm_id + amount + ±120s timestamp window), classifies results (Matched, Amount Mismatch, Status Mismatch, Missing in Source A, Missing in Source B, Duplicate, Ambiguous), writes per-checkpoint summary CSVs and detailed breaks CSVs, emits an execution log, and is idempotent for repeated runs.

## Technical Context

**Language/Version**: Python 3.10+

**Primary Dependencies**: `pandas`, `pyproject` metadata to include `pytest`, `click` (for CLI), and `python-dateutil`.

**Storage**: File-based CSV outputs; no database for this phase.

**Testing**: `pytest` for unit and integration tests; fixtures under `specs/001-cardless-us-on-us-recon/fixtures`.

**Target Platform**: Linux servers and developer Windows workstations (CLI).

**Project Type**: Library + CLI tool (`src/recon/` with `cli/` entrypoint).

**Performance Goals**: Process daily files within 15 minutes for up to 10,000 transactions per checkpoint per day on a local developer machine (single process); design for streaming/batch extension later.

**Constraints**: Deterministic, auditable outputs; no silent failures; exact amount matching (zero tolerance); fallback timestamp window ±120 seconds.

**Scale/Scope**: MVP covers cardless deposit Us-on-Us flow only; later features (pricing, settlement) out of scope.

## Constitution Check

The following checks are satisfied or planned:

- Traceability fields: plan and output contract include `transaction_id`, `source_file`, `source_row`, and `audit_id` (see `contracts/output-contract.md`).
- Break handling: reporter will always emit a break CSV with reason codes and source pointers; parser will surface malformed rows as breaks.
- Idempotency: `ReconChecker` will use stable match keys and write outputs with `audit_id` per run; tests will include idempotency checks that re-run the engine and assert no duplicate matches/breaks.
- Test fixtures: realistic fixtures are included under `/specs/001-cardless-us-on-us-recon/fixtures`.
- Matching rules: documented in this plan and exercised by unit tests (including ambiguous fallback scenarios).

If CI automation does not yet run the Constitution Check, add a task in `tasks.md` to implement the CI check (see tasks-template updated earlier).

## Project Structure

Documentation (this feature)

```text
specs/001-cardless-us-on-us-recon/
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
├── contracts/
│   └── output-contract.md
├── checklists/
│   └── requirements.md
└── fixtures/
    ├── ej.csv
    ├── switch.csv
    ├── payments.csv
    └── fps.csv
```

Source Code (recommended layout)

```text
src/recon/
├── __init__.py
├── cli.py                # CLI entrypoint using click
├── loader.py             # CSV loaders for each source
├── engine.py             # ReconChecker engine, per-checkpoint config
├── matcher.py            # Matching logic and fallback implementation
├── classifier.py         # Classification rules
├── reporter.py           # Summary + break CSV writer
└── utils.py              # shared utilities (timestamps, parsing)

tests/
├── unit/
├── integration/
└── fixtures/ (symlink or copy from specs/.../fixtures)
```

**Structure Decision**: Use a single Python package `src/recon/` exposing a CLI and importable engine. This keeps the core matching/classification logic reusable for future streaming or service wrappers.

## Complexity Tracking

No constitution gate violations remain after applying clarifications. The plan maintains a simple file-based approach (no DB) to minimize scope and keep auditability explicit.

