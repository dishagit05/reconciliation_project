# research.md

## Decisions

- Fallback timestamp window: ±120 seconds (2 minutes). Rationale: balances small clock skew and operational delays while limiting ambiguous candidate set size.
- Amount tolerance: exact match (zero tolerance). Rationale: financial correctness requires exact cents matching; small rounding allowances can hide systemic problems and are out-of-scope for initial engine.
- Status mapping: treat `COMPLETED`, `SUCCESS`, and `SETTLED` as canonical `Completed`. All other status values are compared literally and result in `Status Mismatch` when not equivalent.

## Alternatives Considered

- Tolerance-based amount matching: rejected for initial phase to preserve strict auditability; can be added later with explicit justification and tests.
- Heuristic fuzzy matching by free text or amounts: rejected to maintain determinism and avoid silent auto-resolutions.

## Test Strategy

- Unit tests for each component: loader, matcher, classifier, reporter.
- Integration tests using realistic fixtures to cover matched, amount mismatch, status mismatch, missing, duplicate, malformed, and late-arrival scenarios.
- Idempotency tests: run twice and assert no duplicate matches/breaks.

## Rationale

Decisions prioritize auditability, determinism, and safety: strict matching rules and explicit break listings ensure operators can investigate and correct upstream issues rather than masking them.
