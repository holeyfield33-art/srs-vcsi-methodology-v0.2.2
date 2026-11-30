# Input schema and partial-assessment walkthrough

[Repository overview](../README.md) · [CLI and scoring guide](README.md) · [Changelog](../CHANGELOG.md)

This guide describes the existing v0.1.0 JSON format. The scoring and evidence rules remain frozen at v0.2.2. Examples are synthetic; their references are illustrative declarations, not real execution records or historical case grades.

## Start with incomplete evidence

Run from `implementation/`:

```sh
python3 -m vcsi report examples/partial-assessment.json
python3 -m vcsi report examples/partial-assessment.json --format markdown
```

The [complete runnable input](examples/partial-assessment.json) contains one partially assessed indicator and a mandatory dynamic check whose native dependency was unavailable. All omitted indicators stay unassessed. Its output is:

| Record | Result |
|---|---|
| V3.3 | ASSESSED_PARTIAL, bounds [0,3], primary status INCOMPLETE; no confirmed deficiency finding |
| VCSI | Interval [0.0,100.0], coverage 0.0%, no point score |
| EPI and EPI-pre | NOT_ASSESSED, coverage 0.0%, no numerical total |
| Gate | HOLD: H2 for the incomplete mandatory check, H4 for missing independent review, H4 for missing owner authorization, H5 for unresolved isolation evidence |

The VCSI interval is broad because the other fifteen VCSI indicators are unassessed. A lone inspected path does not establish repository-wide quality. If every indicator is unassessed, no interval is computed either.

The partial indicator uses `rationale` to explain the environment restriction, `evidence_refs` to identify the records, `check_ids` to link the incomplete check, and frozen reason codes to describe uncertainty. It has no finding or nonzero lower bound. An environment error does not itself prove that the product is defective.

**[0,3] does not assert a grade-3 defect.** It retains the unresolved possible severity. This interval requires no `upper_bound_justification`; that field is required only when narrowing a partial upper bound below 3. Record `RESULT_INCOMPLETE` when execution started but did not finish, `EXECUTION_NOT_RUN` when a check is known not to have run, and `EXECUTION_UNKNOWN` when its execution/result cannot be established.

## Exact object fields

Objects are closed: unknown keys are rejected. Required keys must be present even when their values may be null. JSON has no comments. Preserve extra narrative in a referenced artifact rather than adding undocumented fields to these objects.

Top-level required keys are `schema_version` (integer 1), `methodology_version` (`v0.2.2`), `assessment_id`, `scope_id`, `scope_kind`, `candidate_sha`, `reviewer_id`, `indicators`, `findings` and `gate`. Candidate SHAs are full lowercase 40-character Git hashes. Scope kinds are `whole_repository`, `change_slice` and `calibration_packet`.

### Checks: every key below is required

| Key | Type / allowed values |
|---|---|
| `id` | Unique nonempty string |
| `mandatory` | Boolean |
| `invariant_id` | Nonempty string identifying the checked obligation |
| `method` | `static` or `dynamic` |
| `oracle` | Nonempty string or null |
| `required_candidate_sha` | Full SHA or null |
| `required_environment` | Nonempty string or null |
| `outcome` | `NOT_RUN`, `PASS`, `FAIL`, `INCOMPLETE`, `UNKNOWN` or `NOT_APPLICABLE` |
| `candidate_sha` | Full SHA or null |
| `environment` | Nonempty string or null |
| `evidence_refs` | Array of nonempty reference strings; use [] if unavailable |

The SHA/environment keys are nullable, not optional keys. A result is bound only when:

```text
check.candidate_sha == check.required_candidate_sha == assessment.candidate_sha
check.environment == check.required_environment == gate.target_environment
check.oracle is non-null and check.evidence_refs is nonempty
```

Environment labels must match exactly. Recording the actual environment does not turn an incomplete result into PASS. A mandatory check without a bound PASS yields H2. A claimed PASS/FAIL with conflicting or missing binding also yields H3. A grade-0 complete indicator needs completed, bound PASS checks; a partial indicator can reference an incomplete check without claiming a defect.

### Critical invariants: every key is required

```json
{
  "id": "INV-ISOLATION",
  "critical_impact_condition": "Untrusted code reads the protected fixture or performs a forbidden write.",
  "check_ids": ["CHECK-NATIVE-SUITE"]
}
```

Each referenced check must exist and carry the same `invariant_id`. The input must still include `critical_impact_condition` when execution is incomplete. Missing checks or insufficient bound PASS evidence produce H5; they do not automatically establish a B finding.

For a suite covering several invariants, use separately identified check records for each registered obligation/oracle, referencing the relevant portions of the same execution log where appropriate. Do not multiply the claimed execution count. A passing prefix of an incomplete suite does not make the whole suite PASS; a completed subcheck can be recorded separately only when its own oracle is established by the retained evidence.

### Holds: every key is required

```json
{
  "rule_id": "H3",
  "reason": "An additional evidence-chain conflict awaits resolution.",
  "evidence_refs": ["synthetic:conflicting-receipt"]
}
```

The key is `rule_id`, not `id`. Allowed values are H1–H5. Holds use only these three fields. Leave `gate.holds` empty when all holds are already derivable from checks, critical invariants and review/authorization records. Add explicit holds for additional documented conditions; copying automatic holds creates repeated entries without adding evidence.

### Gate and attestations

All gate keys are required: `register_frozen`, `decision_owner`, `target_environment`, `identity`, `independent_review`, `owner_authorization`, `checks`, `critical_invariants`, `blockers`, `holds`, `discoveries`.

| Key | Shape |
|---|---|
| `register_frozen` | Boolean; false produces H3 |
| `decision_owner` | Nonempty string or null; null produces H4 |
| `target_environment` | Nonempty string matching the registered environment |
| `identity` | Exactly `candidate`, `evidence_integrity`, `scope`, `environment`; each has `established` (boolean) and `evidence_refs` (array) |
| `independent_review`, `owner_authorization` | Each has exactly `required` (boolean), `complete` (boolean) and `evidence_refs` (array) |
| Remaining gate records | Arrays, including [] when no records exist |

An established identity or completed attestation requires evidence references. Missing required review and missing required owner authorization are separate H4 reasons. Do not change requirements or claim completion merely to remove a HOLD. These records are supplied declarations; the tool does not authenticate them.

### Indicator records

`indicator_id` and `assessment_state` are required. The generated template supplies common fields. Other accepted keys are:

| Keys | Use |
|---|---|
| `grade_lower`, `grade_upper` | Integer 0–3 for assessed rows; null for unassessed/N/A rows |
| `rationale`, `evidence_refs` | Required nonempty rationale/references for partial or complete assessments |
| `check_ids`, `finding_ids` | Arrays referencing supplied check/finding IDs |
| `unresolved_reason_codes` | Frozen reason-code array; partial assessments require unresolved reasons; complete assessments require [] |
| `applicability_reason` | Required for NOT_APPLICABLE |
| `upper_bound_justification` | Required when a partial upper bound is below 3 |
| `chronology`, `observation_state`, `chronology_basis_kind` | EPI timing/observation fields; allowed values are listed in the README |
| `decision_ref`, `implementation_ref`, `ordering_basis`, `linkage_ref` | EPI decision/use evidence and ordering references |

Omitted indicator IDs remain NOT_ASSESSED; omission is not N/A. Nonzero lower bounds require linked findings establishing that grade. Complete grade 0 requires completed scoped evidence, not just an absence of reported defects.

**A nonempty upper-bound explanation passes the software's structural check, not a substantive review.** Explain, for that particular indicator and scope, which evidence excludes each higher anchor. Repeating “no material deficiency observed in the examined paths” does not resolve uninspected paths. Missing execution or candidate linkage alone cannot justify capping possible severity. Keep a conservative upper bound when the evidence cannot exclude higher grades; the original rubric remains authoritative.

### Findings, blockers and discoveries

| Record | Required keys | Additional accepted keys |
|---|---|---|
| Finding | `id`, `episode_id`, `primary_indicator`, `supported_grade`, `requirement_id`, `observed_behavior`, `expected_behavior`, `materiality`, `evidence_refs` | `independent_obligation_justification`, `correct_first_justification` |
| Blocker | `id`, `rule_id`, `status`, `invariant_id`, `candidate_sha`, `environment`, `evidence_refs`, `rationale`, `independent_reviewer_id`, `confirmation_refs` | None |
| Discovery | `id`, `status`, `reason`, `evidence_refs`, `closure_refs` | None |

Blocker rule IDs are B1–B5 and statuses are SUSPECTED, CONFIRMED or REJECTED. A confirmed blocker requires a different recorded reviewer and confirmation references; B3 also requires a registered critical impact condition. A discovery is OPEN or CLOSED; closure needs evidence. These are recorded claims, not automatic independent confirmation.

## Preserve every hold reason

Read the full `gate.holds` array. The same H rule can occur for different obligations. For example, incomplete course, authentication and isolation checks can produce three distinct H5 reasons; independent review and owner authorization can produce two H4 reasons. A summary may group them by rule ID, but must preserve every unresolved obligation. Deduplicating the rule labels must not silently discard a hold.

Package integrity and exact report replay confirm that the supplied records were preserved and calculated consistently. They do not independently validate grades, upper-bound exclusions, evidence truth, freeze chronology or reviewer independence. Keep those reviews separate.
