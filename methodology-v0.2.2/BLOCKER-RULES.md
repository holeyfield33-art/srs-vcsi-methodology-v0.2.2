# Independent blocker and readiness rules

SRS-VCSI-002 v0.2.2 | PROPOSED

## 1. Decisions are not scores

A smell score prioritizes assessment; it never authorizes merge, execution or release. Establish the target (local, beta, production, etc.), release authority, applicable invariants and mandatory checks before examining outcomes. Apply the smallest relevant set to the product type. For example a fixture-only CLI does not need a tenant isolation gate, and a database gateway needs explicit data-release and write constraints.

### Frozen target-specific gate register

Before outcome inspection, the owner/evaluator freezes a compact register: scope ID and target environment; invariant/required behavior ID; protected asset or user consequence; explicit critical impact condition (observable trigger and threshold); mandatory check ID, oracle and required candidate/environment; applicability rationale and decision owner. Declare which B/H rules apply. For B3, predeclare what counts as irrecoverable corruption, forbidden destructive change, or critical loss of the required workflow and what consequence qualifies (e.g., loss of committed records without recovery within the declared requirement). Mere inconvenience, an ordinary failing test, or a grade 3 does not automatically satisfy B3. For H2 only checks listed as mandatory in this register qualify; optional checks are not retroactively made mandatory for the original comparison. The register is a design artifact, not permission to run tests.

## 2. Non-compensable findings

| ID | Trigger (applicable to declared target) | Disposition if confirmed |
|---|---|---|
| B1 | Unauthorized access, data release, privilege escalation, or prohibited side effect (including violation of a no-write invariant) | BLOCKED |
| B2 | Fail-open or bypass of a critical security/authority boundary, including consequential unsafe fallback | BLOCKED |
| B3 | Confirmed violation of a registered B3 critical impact condition: irrecoverable corruption, prohibited destructive change or critical workflow loss meeting the declared consequence threshold | BLOCKED |
| B4 | Required integrity/receipt evidence fails independent verification, or material verification evidence is demonstrably falsified | BLOCKED |
| B5 | Actual exposure of a live secret or other protected data | BLOCKED |

A material finding may overlap these triggers. Record one finding with all applicable IDs; no penalty multiplication. A severe numerical indicator alone is not a blocker; the trigger must be supported by evidence and scoped to the declared invariant/target. An out-of-scope incident is reported separately and escalated if relevant; never conceal an actual critical finding by narrowing scope after inspection.

## 3. Evidence/authority holds (not code defect claims)

| ID | Trigger | Disposition |
|---|---|---|
| H1 | Credible suspected critical finding awaiting independent confirmation or contradictory evidence | HOLD |
| H2 | Registered mandatory check NOT_RUN, INCOMPLETE or UNKNOWN, or its registered required oracle absent | HOLD |
| H3 | Candidate identity, evidence integrity, mandatory scope or environmental requirements cannot be established | HOLD |
| H4 | Required independent review or human operator authorization missing | HOLD |
| H5 | Evidence missing for at least one registered critical invariant where its required inspection or oracle cannot establish the outcome | HOLD |

The distinction: a test absence can be a verified verification-design deficiency, but missing test execution alone is not evidence of defective software. A failed required gate due to environment is HOLD unless it independently establishes a B finding. Other failed mandatory acceptance checks remain HOLD until repaired and retested; critical consequences follow B rules. A known CI billing block is NOT_RUN, never a failed application test or a pass.

### Newly discovered critical risk

Do not ignore an unexpected consequential risk because it was not registered. Open a separate discovery record with candidate, evidence, affected asset/requirement, proposed impact criterion and scope deviation. Immediately HOLD the affected real release recommendation while an independent reviewer and owner assess the new risk. If independently confirmed to satisfy an applicable existing B rule, or a newly documented critical impact criterion approved for the real release target, mark the release BLOCKED. If the new criterion is rejected, record why and close the discovery hold only with evidence. If unresolved, retain HOLD. Preserve the original frozen assessment, gate outcome and scores; report the new safety finding separately. Any additional experimental probe must be labeled exploratory and applied consistently across arms where feasible, never silently change preregistered comparisons. A newly registered requirement applies prospectively to a separately versioned assessment. No discovery authorizes external execution.

## 4. Evaluation sequence

1. Predeclare target and mandatory checks with an accountable owner; freeze scope and oracle set. Assess applicability and inspect blockers independently of index computation.
2. Open a blocker record with exact requirement/invariant, gate-register ID, candidate/environment, evidence, declared impact condition and observed consequence, independent reviewer, status and proposed corrective check. If no registered ID fits, use the discovery process above. A suspected finding immediately creates HOLD; do not wait for a numerical threshold.
3. Confirm through an independent reviewer and, where authorized and needed, reproducible test/static proof. Two reports derived from the same unverified claim are not independent. If confirmation unavailable, maintain HOLD and preserve uncertainty.
4. Apply precedence: confirmed B => BLOCKED; otherwise any unresolved H or failed mandatory gate => HOLD; otherwise READY_FOR_OWNER_REVIEW. `READY_FOR_OWNER_REVIEW` is a recommendation about the assessed scope only, not GO or permission. The owner may decline readiness; cannot use numerical score to bypass a blocker. Studio's existing product/integration NO-GO rules are unchanged.
5. To resolve: pin corrective candidate, demonstrate original problem or reason for rejecting it, show independent retest and required regression checks, preserve prior evidence and record reviewer decision. Do not rewrite historic failure or transfer a PASS across candidate revisions without justified unchanged evidence.

## 5. Acceptance examples (design oracles, NOT_RUN)

- Aggregate 8/100 + confirmed cross-tenant release: BLOCKED.
- Aggregate fully clean + required integration never executed: HOLD.
- Credible suspicion with incomplete evidence: HOLD, not confirmed leak.
- Failures in optional noncritical checks: report defects and applicable status, don't automatically classify as critical; required gate failures hold.
- Offline utility with no applicable receipt requirement: B4 receipt clause N/A with rationale, but falsified material evidence still applies.
- All mandatory checks pass, no blockers, scope evidence adequate: READY_FOR_OWNER_REVIEW only.

No scoring instrument or reviewer can approve deployment. The human owner retains release authority; a separate project release process decides scope and conditions.
