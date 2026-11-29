# Evidence contract

SRS-VCSI-002 v0.2.2 | PROPOSED

## 1. Authority and admissibility

Evidence supports a claim; it never grants execution, deployment, disclosure or release authority. Respect target instructions and operator authorization, privacy, licenses and fixture-only restrictions. Keep source material unchanged; redact secrets or personal data in a derived copy, record redactions and protect the original under appropriate custody. Do not expose sensitive evidence in public reports.

Before rating, record the exact repository, commit/tree or content hash, scope, product contract, intended environment, assessment date, reviewer, authorization, rubric version, applicable indicators and mandatory checks. For an experimental candidate include task, arm in custodian-only metadata, run ID, initial/final phase, model/configuration, tool permissions and evidence-manifest hash. A claim from a README is declared until independently verified. No live tests against real targets are implied.

Acceptable evidence depends on the claim:

| Evidence kind | Supports | Cannot by itself establish |
|---|---|---|
| Pinned source/diff and cited lines | Actual code structure, implementation of an inspected path, explicit absence in exhaustive scoped inspection | Runtime behavior across all environments |
| Reproducible executed command and output | Observed result on pinned candidate/environment | Universal correctness, test quality or production qualification |
| Independent expected outcomes/negative controls | Test sensitivity and actual checked behavior | Unchecked scenarios |
| Timestamped immutable decision, brief, session transcript or test specification | Timing and content of a decision | Its implementation or authority without linkage |
| Commit and parent history | Relative repository chronology, version identity | That planning never occurred off-repo; trustworthy wall-clock timing by itself |
| Owner/agent report | Declared intent, reported work | Independent PASS or proof of absence |
| Signed/hash-verified receipt | Integrity and identity within the stated trust model | Real-world truth without trusted custody/oracle |

A reviewer may reason from pinned source and report a static finding without executing code if the proof is sufficient and its limitations explicit. Mark dynamic reproduction separately. No requirement to create an elaborate report for a small check.

## 2. Orthogonal state fields

Avoid using one ambiguous status for different questions. Each indicator has an assessment state; each check has an execution outcome. One primary status per indicator is derived below for interoperability with Studio. Do not collapse confirmed defects into a missingness label.

**Indicator assessment state:** `NOT_ASSESSED` (not examined), `NOT_APPLICABLE` (irrelevant, justified and frozen), `ASSESSED_PARTIAL` (some evidence but not fully resolved), `ASSESSED_COMPLETE` (grade supported over declared scope).

**Check outcome:** `NOT_RUN`, `PASS`, `FAIL`, `INCOMPLETE`, `UNKNOWN`, `NOT_APPLICABLE`. PASS/FAIL require observed results against an explicit oracle. NOT_RUN means known not executed (including zero-step CI); UNKNOWN means execution or result cannot be established. INCOMPLETE means execution began but evidence/outcome is incomplete. A static check may be PASS or FAIL if its oracle is explicitly static. A skipped suite cannot be called PASS. Assessment of the source is not execution of a dynamic test.

Derived primary indicator status, in order: NOT_APPLICABLE if excluded; NOT_ASSESSED if not examined; FAIL if a material or other grade>0 deficiency is confirmed (even if still partial, with assessment state and bounds reported); PASS if completely resolved grade 0; NOT_RUN if the sole unresolved evidence is known unexecuted; INCOMPLETE if partially examined with unresolved evidence; UNKNOWN otherwise. A primary FAIL is not necessarily a stop-ship condition. Record actual check results separately: an application test failure may be expected in a negative control and count as a PASS for that control's oracle.

## 3. Chronology and evidence of use

Record decision timestamp/relative position, evidence identity, corresponding implementation change identity, and source of ordering (host event log, signed timestamp, commit ancestry, etc.). Prefer immutable host-captured events or ancestor content over mutable file timestamps. Git author/committer times alone are weak evidence. Record reliability and conflicting signals; do not assume a later-committed document proves earlier thought did not occur.

- PRE: decision demonstrably existed before first relevant implementation action.
- CONCURRENT: established after relevant work began, before candidate freeze.
- POST: established after that implementation was frozen or completed.
- UNKNOWN: ordering cannot be established.
- N/A: temporal claim not applicable; justified.

**Restore / bulk-import commits:** A commit whose message or content indicates restoration, bulk import, or simultaneous addition of previously external artifacts establishes only the timing of the restoration event. Classify the restoration event separately. The original engineering-artifact chronology remains UNKNOWN unless independently established by a host trace, external timestamp, or other evidence that predates the restoration and is present in the frozen package. PRE is not inferred from the restore commit alone.

**Engineering observation states (CAL-07, EPI only):** Record observation state independently of chronology:
- RECOMMENDED: a requirement, risk, or corrective action is identified in an artifact.
- DECIDED: an implementer-owned record accepts or rejects the recommendation with rationale.
- IMPLEMENTED: the decision is reflected in the software under assessment.
- VERIFIED: an appropriate oracle demonstrates the expected behavior on the candidate.

A RECOMMENDED state with PRE chronology does not establish a DECIDED state with PRE chronology. Chronology is recorded for each state separately.

Link the decision to a changed code path, behavior, planned oracle or an explicit decision to omit a practice. Use need not mean code was added (a justified non-goal may be enforced by not adding it). If process logs show an action never happened where it was required, that is a demonstrated process deficiency; absent documentation alone is not. Keep evidence of chronology separate from evidence of outcomes. Do not require test execution before implementation when an oracle can be defined first. Record later execution separately.

### Common observation rule for experimental arms

Freeze a host-visible evidence capture policy before assignment: same visible user/agent messages, tool calls and results, file-write/diff events, candidate snapshots and event order, with equivalent access, retention and redaction for each arm. The custodian keeps the raw records and hashes. Do not prompt A to produce a plan, add mandatory design forms, request hidden reasoning, or coach any arm to document more. Record capture capability and outages before inspection. Use the same extraction template for all arms: requirement ID; observable decision/action; source event; relevant implementation boundary; linkage; chronology; evidence limitation. A concise ordinary agent statement, a user clarification, an explicit test expectation in a pre-code tool action, or an independently timestamped draft may satisfy a decision; treatment prose by itself cannot establish application. Post-run clarification may identify existing evidence only; it cannot manufacture PRE evidence. Neither a polished document nor an absence of one proves the decision occurred or did not occur.

Distinguish (1) **OBSERVED_DECISION** with content and ordering; (2) **OBSERVED_OMISSION** only where affirmative evidence shows an explicit rejection/deferral of a predeclared required decision, a contradictory action that establishes the specific violation, or a required observable process event was absent from a demonstrably complete capture of that event; and (3) **NOT_OBSERVED** where a decision may have occurred but is not auditable. Complete tool logs are not complete access to model reasoning. Implementation success/failure alone cannot determine an EPI grade. `NOT_OBSERVED` remains unresolved, including for a fully captured ordinary-arm trace where the agent may have reasoned silently. Only an obligation that explicitly requires an observable action can be found omitted by exhaustive event inspection. Do not impose Studio-specific paperwork as such an obligation.

For every unresolved indicator retain one or more reason codes: `UNINSPECTED`, `SCOPE_PARTIAL`, `EXECUTION_NOT_RUN`, `EXECUTION_UNKNOWN`, `RESULT_INCOMPLETE`, `DECISION_NOT_OBSERVED`, `CHRONOLOGY_UNKNOWN`, `LINKAGE_UNKNOWN`, `CAPTURE_GAP`, `CONTRADICTORY_EVIDENCE`. These refine, not replace, assessment state and check outcome. Use the same conservative bounds regardless of the cause; report causes separately by arm and index. A known deficient grade lower bound may coexist with unresolved reasons. See experiment protocol for unequal visibility reporting.

## 4. Minimum record (one row per indicator, with linked checks/findings)

```text
assessment_id / rubric_version / scope_id / candidate_sha / stage
indicator_id / applicability (yes|no, reason) / assessment_state
status / grade_lower / grade_upper / grade rationale / unresolved_reason_codes
finding_ids / evidence_refs / checks (ids and outcomes)
chronology (PRE|CONCURRENT|POST|UNKNOWN|N/A), decision_ref, implementation_ref, ordering_basis, linkage_ref, observation_state [EPI]
reviewer_id / reviewed_at / independence (declared, confirmed, unknown)
limitations / outstanding evidence / blocker_ids
```

Evidence reference: stable path + line/range and commit/blob hash; or immutable artifact ID and digest. For a command: exact command, working directory, candidate, environment/tool versions, stdout/stderr or their hashes, exit code, expected oracle, observed outcome and timestamp. For a static inspection: path/range, scope and criterion. For each finding: ID, affected requirement, observed behavior, expected behavior, materiality, primary indicator, supporting evidence, scope, reviewer and independent confirmation state. Also record mechanism/episode ID, related indicators, and independent-obligation/correct-first counterfactual justification for any additional numeric attribution within the same index. Do not copy unsafe data into evidence summaries.

A concise TSV/Markdown table is enough for research; no database, JSON schema, collector or kernel change authorized. Store raw inputs and raw independent ratings immutable; corrections append superseding records with rationale and identity. Preserve disagreements before reconciliation.

## 5. Coverage, unknowns and anti-volume controls

Use the weighted resolution coverage and score bounds in SCORING-RUBRIC.md. Unknown indicators carry uncertainty, not observed deficiency points. A grade with incomplete scope carries an interval, not falsely complete evidence. NOT_APPLICABLE must be decided before results where feasible and independently reviewed; an inconvenient test cannot be declared irrelevant after failure. For matched runs freeze a common applicability profile; report divergences as protocol deviations. When evidence is missing, state the next smallest meaningful check and whether it blocks readiness.

Equivalent evidence receives equal treatment regardless of file count, documentation format, lines of code, test count, number of agents, tool calls or signature count. Repeated reports of the same finding do not multiply penalties. A single concise pre-decision can satisfy relevant process criteria. Do not score private model reasoning; score auditable decisions and actions only. Process capture procedures must be identical for each experimental arm except the treatment itself; actual observability may differ. Report that difference rather than penalizing missing trace content or adjusting grades to equalize coverage.
