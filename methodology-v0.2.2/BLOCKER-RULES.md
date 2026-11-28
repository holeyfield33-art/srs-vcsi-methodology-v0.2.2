# Independent blocker and readiness rules

SRS-VCSI-002 v0.2.2 | PROPOSED

## 1. Decisions are not scores

A smell score prioritizes assessment; it never authorizes merge, execution or release. Establish the target (local, beta, production, etc.), release authority, applicable invariants and mandatory checks before examining outcomes. Apply the smallest relevant set to the product type. For example a fixture-only CLI does not need a tenant isolation gate, and a database gateway needs explicit data-boundary checks.

## 2. Blocker categories

B-type (consequential, non-compensable):
- B1: Unauthorized access, effect, or release of protected data or capability.
- B2: Fail-open behavior on a required control.
- B3: Confirmed consequential impact on a critical invariant.
- B4: Integrity evidence for a mandatory claim fails verification.
- B5: Secret or credential exposure in logs, artifacts, or configuration.

H-type (holds preventing release recommendation):
- H1: Suspected but unconfirmed critical impact.
- H2: Registered mandatory check NOT_RUN on the exact candidate.
- H3: Identity or integrity of the candidate cannot be established.
- H4: Independent review required but not performed.
- H5: Evidence missing for a critical invariant that the scope requires.

Missing execution is not a defect. H2 applies only when a registered mandatory check was not run.

## 3. Gate recommendations

Report gate status separately from numerical grades. A numerical score never authorizes release. Confirmed B-type blockers require independent confirmation before any release recommendation.

(Full original content preserved from frozen package; see repository for complete rules.)
