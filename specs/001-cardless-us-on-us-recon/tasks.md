- [ ] T001 Create project structure `src/recon/`, `tests/`, `specs/001-cardless-us-on-us-recon/fixtures`
- [ ] T002 Initialize Python project with `pyproject.toml` and `requirements.txt` (include `pandas`, `pytest`, `click`, `python-dateutil`)
- [ ] T003 [P] Add CI workflow `/.github/workflows/recon-ci.yml` with Constitution Check step
- [ ] T004 [P] Add base developer docs `README.md` and `specs/001-cardless-us-on-us-recon/quickstart.md`

---

## Phase 2: Foundational (Blocking prerequisites)

- [ ] T005 Implement CSV loader in `src/recon/loader.py` (parses CSV, emits `TransactionRecord` with `source_file` and `source_row`)
- [ ] T006 Implement `TransactionRecord` dataclass and parsing helpers in `src/recon/models.py`
- [ ] T007 Implement matching utilities in `src/recon/matcher.py` (primary `transaction_id` match + fallback `atm_id`+`amount`+±120s)
- [ ] T008 Implement classification rules in `src/recon/classifier.py` (Matched, Amount Mismatch, Status Mismatch, Missing in Source A, Missing in Source B, Duplicate, Ambiguous)
 - [ ] T009 Implement reporting in `src/recon/reporter.py` (write summary CSV and breaks CSV per `contracts/output-contract.md`). Reporter MUST generate deterministic `break_id` derived from (`checkpoint`, `match_key`, `run_date`) using a stable canonicalization and hashing (e.g., SHA256 hex of `{checkpoint}|{match_key}|{run_date}`).
 - [ ] T009A Validate reporter outputs include traceability fields (`transaction_id`, `source_file`, `source_row`, `audit_id`) and add unit/integration tests `tests/unit/test_reporter_traceability.py` and `tests/integration/test_reporter_breakid_stability.py` that verify `break_id` determinism across reruns (same inputs/date range ⇒ identical `break_id`s for the same underlying breaks).
- [ ] T010 Implement `ReconChecker` engine in `src/recon/engine.py` that wires loader, matcher, classifier, reporter
- [ ] T011 Implement CLI entrypoint in `src/recon/cli.py` (commands: `run --start --end --input-dir --output-dir`)
- [ ] T012 [P] Add unit tests for loader, matcher, classifier, reporter in `tests/unit/test_*.py`
- [ ] T012A Add parser validation unit test `tests/unit/test_parser.py` to assert `amount` values use exactly two fractional digits and malformed amounts are parse breaks
- [ ] T013 [P] Add integration test scaffold `tests/integration/test_end_to_end.py` using fixtures from `specs/001-cardless-us-on-us-recon/fixtures`
- [ ] T014 Add idempotency integration test `tests/integration/test_idempotency.py` (run twice, assert no duplicate matches or duplicate breaks) and explicitly assert that `break_id` values for identical underlying breaks are unchanged between runs.
- [ ] T015 Add fixtures integration helper `tests/conftest.py` to load `specs/.../fixtures` into test runs

---

## Phase 3: User Story 1 - EJ vs Transaction Switch (Priority: P1)

- [ ] T016 [US1] [P] Add checkpoint config `src/recon/configs/ej_vs_switch.yml` (defines source A: ej.csv, source B: switch.csv, field mappings)
- [ ] T017 [US1] Implement checkpoint wrapper in `src/recon/checkpoints/ej_vs_switch.py` that invokes `ReconChecker` with the config
- [ ] T018 [US1] [US1] Implement integration test `tests/integration/test_ej_vs_switch.py` asserting classifications for fixtures (amount mismatch, status mismatch, missing, duplicate, malformed, ambiguous)
- [ ] T019 [US1] [US1] Add reporter verification test `tests/integration/test_ej_vs_switch_reports.py` to validate CSV output schema matches `contracts/output-contract.md`

---

## Phase 4: User Story 2 - Transaction Switch vs Payments System (Priority: P2)

- [ ] T020 [US2] [P] Add checkpoint config `src/recon/configs/switch_vs_payments.yml`
- [ ] T021 [US2] Implement checkpoint wrapper `src/recon/checkpoints/switch_vs_payments.py`
- [ ] T022 [US2] [US2] Implement integration test `tests/integration/test_switch_vs_payments.py` validating expected breaks from fixtures (include status mismatch and ambiguous fallback cases)
- [ ] T023 [US2] [US2] Add reporter verification test `tests/integration/test_switch_vs_payments_reports.py`

---

## Phase 5: User Story 3 - Payments System vs Financial Processing System (Priority: P3)

- [ ] T024 [US3] [P] Add checkpoint config `src/recon/configs/payments_vs_fps.yml`
- [ ] T025 [US3] Implement checkpoint wrapper `src/recon/checkpoints/payments_vs_fps.py`
- [ ] T026 [US3] [US3] Implement integration test `tests/integration/test_payments_vs_fps.py` validating expected breaks from fixtures (include status mismatch and ambiguous fallback cases)
- [ ] T027 [US3] [US3] Add reporter verification test `tests/integration/test_payments_vs_fps_reports.py`

---

## Phase 6: Polish & Cross-Cutting Concerns

 - [ ] T028 [P] Add structured logging and execution `audit_id` emission in `src/recon/utils.py` and ensure all outputs include `audit_id` (breaks CSV, summary CSV, execution log)
- [ ] T029 [P] Add error handling for malformed rows and ensure parser emits `Parse Error` breaks in `src/recon/loader.py`
- [ ] T030 [P] Add documentation updates: `docs/` and update `README.md` with usage and output contracts
- [ ] T031 Add performance test (optional) `tests/integration/test_performance.py` for expected runtime on fixture sizes
 - [ ] T032 [P] Prepare release notes and PR template with Constitution compliance checklist
 - [ ] T033 Document retention and access policy for produced outputs: local CSV files with OS-level file permissions for this phase; defer encryption/central retention to deployment (write `docs/retention-policy.md`)

---

## Dashboards (Specification tasks)

- [x] T034 [P] Add dashboard tasks to the spec and tasks list (this file) describing scope and acceptance criteria
- [x] T035 Create `specs/001-cardless-us-on-us-recon/dashboard.md` that defines dashboard requirements: inputs (summary CSV, breaks CSV), outputs (static HTML), sampling, filters, and retention considerations
- [x] T036 Create `specs/001-cardless-us-on-us-recon/contracts/dashboard-contract.md` that specifies dashboard input contracts and minimal UI elements required for auditability (summary cards, break sample with traceability links)

### Implementation tasks

- [x] T037 Implement static dashboard generator `src/recon/reports.py` (reads summary & breaks CSVs, outputs static HTML)
- [x] T038 Add CLI wrapper `src/recon/dashboard.py` to generate dashboard from CSV outputs
- [ ] T039 Integrate optional dashboard generation into checkpoint wrappers (add `--generate-dashboard` flag and tests)
---

## Dependencies & Execution Order

- Setup tasks (T001-T004) run first.
- Foundational tasks (T005-T015) block the user story phases.
- User Story phases (T016-T027) require foundational completion; stories can be developed in parallel by different engineers.
- Polish tasks (T028-T032) can be worked on incrementally once core functionality is implemented.

## Parallel Opportunities

- Tasks marked `[P]` can be worked on in parallel (CI, docs, unit tests, config additions).
- Integration tests for each user story can be implemented in parallel after foundational tasks complete.
