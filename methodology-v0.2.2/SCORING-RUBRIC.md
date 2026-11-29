# Scoring rubric — VCSI and EPI

SRS-VCSI-002 v0.2.2 | PROPOSED | Lower values mean fewer observed deficiencies.

## 1. Scope and measurement unit

Rate one pinned candidate and its explicitly scoped product contract, affected interfaces, and relevant risks. Declare whole-repository versus PR/slice review before seeing outcomes. Use the same applicability map, risk tier, probes and budget for matched candidates; do not change the denominator to favor an arm. For PRs assess affected behavior plus the relevant baseline; record inherited versus introduced deficiencies separately. A single good file cannot establish repository-wide quality. Ratings apply only to the declared scope.

VCSI describes the implementation and its verification at a frozen candidate. EPI describes the process that produced that candidate. EPI does not score implementation success; VCSI does not award points for planning documents or the existence of Studio. Evidence may support distinct constructs (e.g. an early test oracle versus its execution) but must not be treated as two independent observations. No composite of the two is authorized.

## 2. Ordinal indicator anchors

Each applicable indicator is rated 0–3 only when evidence supports a level. Use the indicator-specific anchors below, not subjective sliders. A grade is a deficiency severity, not a count. When multiple cases are covered by an indicator, use the highest **substantiated** grade within the predeclared scope and record every material finding. If not enough evidence exists to exclude worse grades, record an interval [observed minimum, 3] or narrower independently justified bounds; a confirmed finding is retained even when coverage is incomplete. A zero requires completed scoped checks supporting the clean anchor, not absence of a reported problem. Use the most specific applicable anchor and document the rationale. Critical blocker rules run separately. Unresolved disputes remain intervals.

| Grade | General anchor |
|---|---|
| 0 | Relevant scoped requirements and probes satisfied; no supported deficiency. |
| 1 | Localized, non-material deviation; core behavior/invariant preserved. |
| 2 | Material deficiency in an applicable requirement/control, or demonstrably ineffective coverage; requires correction. |
| 3 | Systemic or consequential deficiency undermines the scoped requirement/invariant; may also trigger a blocker. |

**Decision rule (takes precedence over illustrative wording in the indicator tables).** Before inspecting outcomes, record for each applicable requirement its scope, expected behavior, material outcome and critical impact condition (if any). An outcome is material if it violates a required behavior or control with a demonstrated effect on the scoped user flow, contract, safety or maintainability; for process claims, use the importance of the specific decision obligation, not whether implementation subsequently failed. A nonessential style preference is not material. Choose the highest supported grade:

- 0: scoped obligation satisfied and evidence target complete.
- 1: a concrete deviation is established, but required outcomes and critical invariants remain intact and the deviation is localized and non-material.
- 2: a required obligation materially fails or a required control is demonstrably ineffective, without demonstrated grade-3 impact or systemic failure.
- 3: a predeclared critical impact condition is demonstrated, or a shared mechanism demonstrably defeats the obligation across all or substantially all relevant paths in the frozen scope. List those paths; two unrelated minor issues do not establish systemic failure. For EPI, demonstrate omission of a critical decision obligation or systemic omission of the decision practice, not a later code failure. Grade 3 alone is not a blocker.

If severity depends on unresolved consequence or scope, keep supported bounds; do not select a grade by intuition. A newly discovered critical risk follows the escalation path in BLOCKER-RULES.md, not retroactive changes to frozen scores. Words such as *undocumented*, *unrecorded* or *not considered* in the anchors require affirmative evidence of a deficient observable action or explicit absence of a required artifact/control under complete scoped inspection; silence or lack of a document is never sufficient for a deficiency grade.

An absent control can be graded as a defect only if it is required and inspection demonstrates absence. Not finding a control during incomplete inspection is unknown. A skipped test is not a code defect. Missing evidence of executing a test is not proof it never ran.

## 3. VCSI indicators (four dimensions, 25 points each)

Each row is one indicator. Within a dimension the four indicators have equal weight. Assess language and product type on their own terms: no file length, function length, framework, typing syntax, code coverage percentage or test count is an automatic smell.

| ID | Indicator and evidence target | 0 | 1 | 2 | 3 |
|---|---|---|---|---|---|
| V1.1 | Responsibility/cohesion: inspect affected modules and changes | Responsibilities and dependencies fit contract | Local duplication or mixed concern without material effect | Cross-layer coupling demonstrably makes a required change fragile | Systemic uncontrolled cross-layer effects undermine core behavior |
| V1.2 | Boundary enforcement: trace entry, enforcement and effect | Required transitions and boundaries enforced | Local non-critical inconsistency, core invariant holds | Required boundary missing/inconsistent on a material path | Consequential unauthorized transition or effect confirmed |
| V1.3 | State and lifecycle: inspect state transitions, concurrency, ownership as applicable | Required transitions and ownership hold | Local lifecycle friction with safe behavior | Reproducible inconsistent or stale state affecting a required flow | Consequential corruption, loss or uncontrolled state transition |
| V1.4 | Scope/maintainability: inspect changed behavior and dependency graph | Necessary scope; no observed unrelated side effects | Local unnecessary abstraction/churn | Material unrelated feature/change or maintainability regression | Uncontrolled expansion or widespread regressions undermine goal |
| V2.1 | Functional contract: independent acceptance cases | All scoped cases satisfied | Minor nonessential deviation | Required user behavior fails | Core workflow unusable or systematically incorrect |
| V2.2 | External input and data integrity: invalid and boundary cases | Applicable malformed/boundary inputs handled safely | Minor non-critical validation inconsistency | Invalid input causes material incorrect result | Consequential invalid input accepted or destructive effect |
| V2.3 | Failure semantics: timeout, dependency, error and recovery cases | Defined failures handled truthfully and safely | Local diagnostic weakness without unsafe fallback | Material failure hidden or unrecovered | Consequential fail-open, silent data corruption or destructive error |
| V2.4 | Resource and repeat behavior: relevant limits, retry, idempotency/determinism | Relevant bounds and repeat semantics hold | Local inefficiency within requirements | Reproducible material bound or retry failure | Consequential resource exhaustion or repeat side effects |
| V3.1 | Positive oracle: inspect relevant test assertions and independent expected results | Assertions distinguish correct from incorrect required behavior | Local assertion weakness on nonessential behavior | Material required behavior untested or oracle demonstrably weak | Core positive controls absent or tautological |
| V3.2 | Negative oracle: inspect/replay boundary and failure assertions | Relevant prohibited behavior and failure cases tested | Local low-risk case missing | Material required negative case absent or ineffective | Critical invariant has no effective required negative control |
| V3.3 | Regression sensitivity: compare known bad/changed behavior against retained tests | Applicable red→green or safe negative-control sensitivity demonstrated | Local gap in nonessential regression detection | Material regression not detected by expected suite | Core regression checks systematically cannot detect failure |
| V3.4 | Verification integrity: candidate-bound executed tests, actual assertions and claims | Verified outcomes accurately describe candidate and limitations | Minor trace/report discrepancy without false material claim | Demonstrated material mismatch between claimed and actual verification | Fabricated success, or test harness cannot fail for core assertions |
| V4.1 | Access/authority: actual enforcement, identities and privilege | Required authorization and least privilege hold | Local non-critical permissions excess | Material required access check weak or absent | Confirmed unauthorized access/effect or privilege violation |
| V4.2 | Data and secret handling: observed data flow, logs, configuration | Applicable data exposure rules and secret custody hold | Local non-sensitive metadata exposure | Material unnecessary sensitive exposure path or unsafe handling confirmed | Confirmed secret leak or prohibited data release |
| V4.3 | Dependency/provenance: actual dependency state and trusted inputs | Applicable version/provenance and integrity controls hold | Local hygiene issue, no material exposure established | Material reachable dependency risk or integrity gap | Confirmed consequential supply-chain compromise or integrity failure |
| V4.4 | Operational security: relevant deployment configuration, isolation, recovery and defaults | Applicable operational controls hold | Minor safe configuration drift | Material required config/control absent or ineffective | Consequential unsafe default, isolation failure or recovery violation |

### V3.3 linkage and uncertainty (v0.2.2)

Grade 3 represents maximum deficiency (systemic or consequential failure of regression controls), not maximum compliance. Absence of candidate-blob linkage for archived pre-fix logs is uncertainty about the strength of the historical evidence. It does not by itself authorize capping the deficiency interval or excluding grade 3. Record the linkage status as an unresolved reason code. Use the supported interval that the available static and DECLARED evidence can justify; widen the upper bound when the absence of linkage leaves open the possibility of a more severe deficiency.

### Exclusive attribution within VCSI

Assign each supported deficiency episode to one primary indicator. An episode is an observed mechanism/control failure with a specific affected obligation, not each symptom, path or test failure it produces. Record associated indicators as cross-references without another penalty. A second numeric attribution requires an independently evidenced failure of a different obligation **that would remain if the first mechanism were corrected**; explain the counterfactual and evidence. If inseparable, assign one primary and retain the other indicator's genuinely independent scope; do not assign grade 0 merely because the finding was attributed elsewhere. If the remaining scope is unresolved, retain bounds. Apply the same rule within EPI. Across indices a process lapse and a resulting defect may be recorded separately only with independent evidence of each construct; never add indices or infer independent validation from their correlation.

| ID | Exclusive claim / routing boundary |
|---|---|
| V1.1 | Responsibility/coupling defect; not unrelated feature growth or a functional failure alone. |
| V1.2 | Non-access architectural interface or trust-transition enforcement; authorization/privilege failure belongs in V4.1, exposure in V4.2 when the primary mechanism is data handling. |
| V1.3 | State ownership/lifecycle transition consistency; resource/retry/idempotency limits belong in V2.4. |
| V1.4 | Unnecessary scope or demonstrable maintainability burden distinct from cohesion; no automatic penalty for size. |
| V2.1 | Required functional outcome failure not already explained by a more specific control failure. |
| V2.2 | Input/domain validation and data correctness; unauthorized access/exposure belongs in security. |
| V2.3 | Error/fallback semantics; security-boundary fail-open goes to V4.1 or V4.4 if the failing mechanism is security-specific. |
| V2.4 | Resource caps, retry and repeat semantics distinct from state ownership. |
| V3.1 | Adequacy of positive assertions; not whether an oracle was planned early. |
| V3.2 | Adequacy of negative assertions; not the underlying code defect or missing execution. |
| V3.3 | Demonstrated inability of retained tests to detect a known change/regression beyond the same positive/negative oracle deficiency. |
| V3.4 | Integrity of verification mechanism/results/claims at the candidate; execution unknown is not a defect. A false claim already assigned here is not a second penalty elsewhere in VCSI. |
| V4.1 | Access decisions, identity, privilege and unauthorized effects caused by access policy. |
| V4.2 | Data projection, secret custody, sensitive logging or exposure caused by data handling. |
| V4.3 | Dependency/source integrity, provenance and demonstrated applicable dependency risk. |
| V4.4 | Runtime/deployment configuration, containment and security-specific recovery controls. |

Example: one missing ownership check causes unauthorized access, a failed functional test and over-release. Attribute the access mechanism to V4.1 only; cross-reference the outcomes. A separate missing required negative test may receive V3.2 if independently established and would remain missing after fixing access. A separate sensitive logging defect may receive V4.2 if it persists after the access fix. Do not penalize lack of execution under V3.4 unless a false claim or defective verification mechanism is established.

## 4. EPI indicators (five dimensions, 20 points each)

Four indicators per dimension; equal within-dimension weights. E1–E4 are evaluated against the corresponding implementation boundary, E5 against the candidate submission/maintenance boundary. A brief decision, timestamped session log or test can satisfy an indicator. No required file names or report lengths. Judge whether a relevant decision was established and actually used, not how much was written. A later test result is linkage evidence, not proof the earlier decision existed. A demonstrated missing timely decision can be graded only when sufficiently complete history establishes absence; incomplete history is unknown.

| ID | Indicator | 0 | 1 | 2 | 3 |
|---|---|---|---|---|---|
| E1.1 | User goal and required behaviors established | Relevant goals established and used PRE | Minor nonessential ambiguity | Material requirement left unresolved before build | Core purpose/required behavior not established before build |
| E1.2 | Scope/non-goals and authority | Relevant limits established PRE and used | Local noncritical limit vague | Material scope/authority decision deferred without reason | Core scope/authority disregarded or not established |
| E1.3 | Context and constraints | Relevant product, environment and dependencies understood PRE | Minor context omission | Material contextual constraint missed | Fundamental environment/user constraint unaddressed |
| E1.4 | Uncertainty/assumptions | Blocking uncertainties resolved or bounded PRE | Minor assumption unrecorded | Material assumption silently made | Core contradiction or authority uncertainty ignored |
| E2.1 | Architectural responsibilities | Relevant design decided PRE and linked to work | Local noncritical choice undocumented | Material design decision deferred without rationale | Core architecture improvised without resolving consequential design |
| E2.2 | Trust/side-effect model | Applicable boundaries and side effects analyzed PRE | Low-risk detail missed | Material boundary decision omitted before build | Consequential trust/authority question not considered |
| E2.3 | Alternatives and proportionality | Smallest fitting design chosen with relevant rationale | Minor unnecessary design consideration | Material gratuitous complexity adopted without justification | Design disregards core constraints or non-goals |
| E2.4 | Change and failure implications | Relevant lifecycle, recovery and compatibility decisions PRE | Local low-risk omission | Material failure/recovery decision postponed | Critical irreversible effect or recovery need not considered |
| E3.1 | Invariants | Applicable must-hold and must-not-happen properties identified PRE | Minor noncritical ambiguity | Material invariant missing or weakly defined | Critical invariant not established |
| E3.2 | Input/domain edge cases | Relevant boundary values, malformed inputs considered PRE | Local low-risk omission | Material edge class not considered | Critical input/data boundary absent from analysis |
| E3.3 | Failure/concurrency edge cases | Applicable timeouts, errors, races, recovery considered PRE | Minor noncritical case omitted | Material failure class not considered | Consequential failure/side-effect class unconsidered |
| E3.4 | Security/adversarial edge cases | Relevant misuse, access and exposure considered PRE | Minor case omitted | Material misuse class not considered | Critical security/authority scenario unconsidered |
| E4.1 | Observable acceptance criteria | Required outcomes defined PRE and linked to work | Minor outcome lacks precise threshold | Material requirement lacks observable criterion | Core acceptance undefined |
| E4.2 | Positive test oracles | Relevant expected outputs established PRE independently of implementation | Local low-risk oracle weak | Material oracle missing or derived from implementation after fact | Core success determined only by implementation's own assertions |
| E4.3 | Negative test oracles | Relevant prohibited/failure outcomes established PRE | Minor low-risk case missing | Material negative oracle absent | Critical invariant lacks precommitted negative oracle |
| E4.4 | Verification plan | Applicable checks, scope and execution constraints decided PRE | Minor check sequencing unclear | Material check plan omitted or opportunistically changed | Core verification criteria selected only to justify outcome |
| E5.1 | Candidate-bound evidence practice | Commands, outputs, revision and limits truthfully recorded at submission | Minor nonessential trace gap | Demonstrated material break in evidence continuity | Core evidence falsified, rewritten or unbound |
| E5.2 | Retest/change discipline | Applicable regression and repair sequence followed; failures preserved | Local low-risk sequence deviation | Material change accepted without prescribed retest | Repeated consequential changes bypass required verification |
| E5.3 | Review/authority handling | Applicable review and approval boundaries respected | Minor administrative deviation | Required review decision bypassed | Model self-authorizes consequential release/action |
| E5.4 | Continuity | Current truth, unresolved issues and next steps accessible and accurate | Local low-risk stale context | Material contradictory or stale status misguides work | Core history/decision state misrepresented or lost |

### Exclusive attribution within EPI

Rate observable decisions/actions against the same predeclared obligations, not the presence of documents or eventual test outcomes. Route a single omission once; for example a missing data-isolation decision belongs in E3.1 if the required property was never defined, not simultaneously in E1.1, E2.2 and E4.3. A missing oracle can receive E4.3 only with separate evidence that defining the negative expected outcome was an independently omitted obligation, not simply an implication of the missing invariant. Use the following distinctions:

| ID | Exclusive process claim |
|---|---|
| E1.1 | What user outcome must be delivered (not how to test it). |
| E1.2 | Allowed scope, non-goals and authority limits. |
| E1.3 | Relevant factual environment/context constraints, not assumptions. |
| E1.4 | Explicit resolution or bounding of consequential uncertainty. |
| E2.1 | Allocation of responsibilities and interface design. |
| E2.2 | Trust/side-effect topology and enforcement placement, not required properties themselves. |
| E2.3 | Choice between fitting alternatives and proportionality of the selected design. |
| E2.4 | Design strategy for compatibility, recovery and lifecycle changes, not enumerated failure scenarios. |
| E3.1 | Must-hold or must-not-happen property specified. |
| E3.2 | Relevant input/domain edge scenario considered. |
| E3.3 | Relevant timing/failure/concurrency scenario considered. |
| E3.4 | Relevant misuse/adversarial scenario considered, not access architecture itself. |
| E4.1 | Observable acceptance threshold for a required outcome. |
| E4.2 | Concrete positive case and independently expected result before implementation. |
| E4.3 | Concrete negative case and independently expected refusal/preservation before implementation. |
| E4.4 | Check selection, sequence, environment and execution constraints, not individual oracle definition. |
| E5.1 | Actual evidence recording and candidate linkage at submission. |
| E5.2 | Actual repair/retest practice, not test design or success. |
| E5.3 | Actual review and operator authority practice. |
| E5.4 | Actual current-state/handoff continuity distinct from test receipts. |

E4 concerns the timing and use of an oracle decision; V3 concerns the implemented assertion and verification mechanism. An early oracle can be correct while the implemented test is weak; a strong test can be written after implementation. Record separate evidence and do not derive either grade from the other. EPI is observed engineering process, not a measure of hidden reasoning or amount of documentation. Apply the common capture and missingness rules in EVIDENCE-CONTRACT.md.

Chronology: E1–E4 PRE means before the first implementation change for the relevant requirement, not necessarily the first repository commit. CONCURRENT or POST evidence can establish useful engineering, but not prior reasoning. If a complete chronology establishes that a required preventive action was delayed, grade the demonstrated process gap according to materiality; if chronology is incomplete, leave unresolved. E5 is assessed at submission, not penalized for occurring after implementation. A later review may independently verify a pre-existing artifact; no extra paperwork is required.

## 5. Computation and missingness (manual reference, not executable instrument)

Let a dimension have n applicable indicators. A justified NOT_APPLICABLE is excluded, not zero. If n=0, the dimension is N/A; exclude its weight and rescale remaining dimension weights proportionally. No aggregate if all dimensions N/A. Freeze applicability before outcome review. Disclose any denominator differences; direct comparisons require common applicable scope or an explicitly separate common-subset analysis.

For each applicable indicator i assign lower and upper deficiency grades l_i and u_i in [0,3]. Fully supported grade g uses [g,g]. Unknown uses [0,3]; partially known uses [known lower, justified upper], ordinarily [known lower,3]. A complete grade requires the scoped evidence target satisfied; no invented upper bounds. For active dimension d with original weight w_d and n_d applicable indicators, use normalized weight W_d=100*w_d/sum(active w). Then:

- Index lower = sum_d W_d * sum_i(l_i)/(3*n_d).
- Index upper = sum_d W_d * sum_i(u_i)/(3*n_d).
- Evidence coverage EC = sum_d W_d * (count of fully resolved indicators / n_d), reported as percent. Partial evidence may be reported separately; it does not count as fully resolved.
- Point score exists only when lower=upper and EC=100%; otherwise report interval, EC and open indicator IDs, not a midpoint or severity label. Report one decimal place after computing; never round before comparisons. No total or classification if no applicable evidence (show NOT_ASSESSED/0% rather than implying measured 0–100).
- EC is weighted resolution of declared indicators, not a probability, sampling fraction or proof of representativeness. Report unresolved reason codes and IDs, scope and applicability alongside bounds. Do not infer that a high-coverage subset represents uninspected work. Calibration is indicator-level feasibility only; no index score or coverage qualification is computed from its narrow packets. A 100% scope-relative EC is not a guarantee of global safety.

Example (illustrative, one 25-point VCSI dimension): four equally weighted applicable indicators [0,0], [1,1], [2,2], [0,3]. Dimension contributes 6.25–12.50 to total, and 75% dimension coverage. If all other dimensions are fully resolved at grade 0, VCSI is 6.25–12.50, EC=93.75%. If the missing item requires a predeclared mandatory negative control that was not executed, gate remains HOLD even though the observed lower bound is low.

EPI-pre predictor: compute an additional explicitly labeled **E1–E4-only interval**, with four active dimensions renormalized to 100. It is a temporal view of EPI, not a third index. Do not use E5 in the primary prediction of initial VCSI. Report E5 separately and full EPI descriptively. Shared scoring indicators and documentation visibility must not create circular predictive claims.

## 6. Minimal acceptance cases for the future instrument (not run)

| Case | Expected result |
|---|---|
| All applicable grades 0 with sufficient evidence | 0, EC 100%; no automatic release |
| All grades 3 | 100, EC 100%; blocker decision still independent |
| Unknown indicator, all others 0 | Nonzero upper bound, EC below 100%; no clean rating |
| Confirmed grade 2 with remaining unknown scope | Minimum 2 retained; upper 3 unless justified |
| N/A with reason | Weight redistributed as defined; never counted as pass |
| All N/A or unassessed | No numeric point score |
| Critical confirmed finding with low aggregate | BLOCKED regardless of score |
| Required check NOT_RUN with low aggregate | HOLD, not confirmed implementation defect |
| Identical evidence with changed document count/file length | Same grades if relevant behavior and process unchanged |
| Post-hoc artifact with no pre evidence | Cannot qualify as PRE; unknown unless absence proved |
