# VCSI scoring and reporting tool — v0.1.0

[Repository overview](../README.md) · [Exact input schema](INPUT-SCHEMA.md) · [Changelog](../CHANGELOG.md) · [Frozen reviewer download](../SRS-VCSI-005.md)

Turn supplied reviewer assessments into VCSI/EPI bounds, evidence coverage and a separate readiness recommendation. This first implementation runs offline with the Python standard library. It does not inspect a repository or assign grades for you.

The implementation follows the frozen [v0.2.2 rubric](../methodology-v0.2.2/SCORING-RUBRIC.md), [evidence contract](../methodology-v0.2.2/EVIDENCE-CONTRACT.md) and [blocker rules](../methodology-v0.2.2/BLOCKER-RULES.md). Those documents, the packets and both published ZIPs remain unchanged. Implementation was authorized after publication of SRS-VCSI-005. The methodology remains a research candidate; software tests establish implementation behavior, not independent detection reliability or commercial qualification.

## Run the example

Requires Python 3.11 or newer; verified with Python 3.12.14. There are no third-party packages, installation steps, service accounts or network calls.

From the repository root:

```sh
cd implementation
python3 -m vcsi report examples/synthetic-assessment.json --format markdown
```

On Windows, use `py -3` in place of `python3`. Confirm the selected interpreter is Python 3.11 or newer.

The example is synthetic, with no historical case grades or real execution claims. It reproduces the rubric's arithmetic example: VCSI **[6.3, 12.5]**, evidence coverage **93.8%**, recommendation **HOLD** because a registered mandatory check is NOT_RUN. Exact values before display rounding are 6.25–12.50 and 93.75%. EPI is unassessed. See the [rendered example report](examples/synthetic-report.md).

For incomplete execution, start with the [partial-assessment walkthrough and exact input schema](INPUT-SCHEMA.md). Its [short runnable example](examples/partial-assessment.json) demonstrates environment binding and automatic H2/H4/H5 holds without assigning a product defect or narrowing unknown severity:

```sh
python3 -m vcsi report examples/partial-assessment.json --format markdown
```

## Assess a candidate

Create a template using the candidate's full Git commit SHA:

```sh
python3 -m vcsi template --candidate-sha FULL_40_CHARACTER_SHA --scope-id my-review --output assessment.json
```

Replace `FULL_40_CHARACTER_SHA` with the actual lowercase SHA. The template starts with all 36 indicators unassessed and its gate on HOLD. Replace `reviewer_id`, declare the actual scope and enter the evidence-backed records under the frozen rules. A missing indicator also stays unassessed; it is never silently excluded or given grade 0.

For narrow P01/P02 or other calibration packets, use `--scope-kind calibration_packet`. This suppresses index aggregates and coverage for VCSI, EPI and EPI-pre while retaining the indicator records and gate recommendation. Other scope kinds are `change_slice` (default) and `whole_repository`. The tool cannot independently determine whether a supplied scope declaration is truthful.

Produce JSON or Markdown:

```sh
python3 -m vcsi report assessment.json --output report.json
python3 -m vcsi report assessment.json --format markdown --output report.md
```

Outputs are created exclusively: existing files, inputs and prior reports are never overwritten. Omit `--output` to print to stdout. `report -` accepts JSON through stdin. Input is UTF-8 JSON, limited to 4 MiB; duplicate keys, non-finite numbers, unknown fields and invalid states are rejected before a report is written.

Exit code **0 means a report/template was produced**, including a HOLD or BLOCKED report. It is not release permission. Exit code **2 means invalid input, an unreadable input or an output error**.

## Input records

Use the generated template and [synthetic input](examples/synthetic-assessment.json) as structural examples. The [exact field reference](INPUT-SCHEMA.md) distinguishes required keys from nullable values and explains partial evidence. The tool accepts schema version 1 and methodology version `v0.2.2` only.

| Record | Fields and meaning |
|---|---|
| Assessment | `assessment_id`, `scope_id`, `scope_kind`, full `candidate_sha`, `reviewer_id`, `indicators`, `findings`, `gate` |
| Indicator identity | One `indicator_id` per V1.1–V4.4 or E1.1–E5.4. Duplicate or unknown IDs are rejected. |
| Assessment state | `NOT_ASSESSED`, `NOT_APPLICABLE`, `ASSESSED_PARTIAL` or `ASSESSED_COMPLETE` |
| Bounds | Assessed rows use integer `grade_lower` and `grade_upper` from 0 to 3. Unassessed/N/A rows use null. Complete rows require equal bounds and no unresolved reasons. |
| Evidence | Assessed rows require `rationale` and `evidence_refs`; `check_ids` link to supplied check records. Completed grade 0 requires completed scoped PASS checks with an oracle and matching candidate/environment. Static checks are supported; no runtime execution is inferred. |
| Partial evidence | Supply the frozen `unresolved_reason_codes`. A narrowed upper bound below 3 requires `upper_bound_justification`. Partial evidence does not count as resolved coverage. |
| Applicability | `NOT_APPLICABLE` requires `applicability_reason`. Excluded indicators/dimensions redistribute weights according to the rubric. Declare applicability before outcome inspection; the software cannot establish that historical ordering. |
| Findings | A nonzero lower bound must equal the highest `supported_grade` of its linked `finding_ids`. Findings include `id`, `episode_id`, `primary_indicator`, `requirement_id`, `observed_behavior`, `expected_behavior`, `materiality` and `evidence_refs`. |
| Duplicate attribution | Multiple numeric attributions from one episode within an index require explicit `independent_obligation_justification` and `correct_first_justification` on the findings. These are reviewer claims to inspect, not automatically verified proofs. |
| EPI chronology | `chronology`, `observation_state`, `chronology_basis_kind` and decision/implementation/order/linkage references remain separate. Restore events or Git dates alone cannot establish original PRE chronology. A PRE recommendation alone cannot establish a completed grade-0 E1–E4 decision/use record. |

Unresolved codes are the frozen `UNINSPECTED`, `SCOPE_PARTIAL`, `EXECUTION_NOT_RUN`, `EXECUTION_UNKNOWN`, `RESULT_INCOMPLETE`, `DECISION_NOT_OBSERVED`, `CHRONOLOGY_UNKNOWN`, `LINKAGE_UNKNOWN`, `CAPTURE_GAP` and `CONTRADICTORY_EVIDENCE`.

EPI chronology uses `PRE`, `CONCURRENT`, `POST`, `UNKNOWN` or `N/A`; observation uses `RECOMMENDED`, `DECIDED`, `IMPLEMENTED`, `VERIFIED` or null. Chronology basis kinds are `git_ancestry`, `host_trace`, `external_timestamp`, `git_timestamps`, `restoration` and `unknown`. Recording an ancestry source does not itself prove a decision was adopted or used; reference that evidence separately.

## Gate records

`gate` is separate from all numerical calculations. Its frozen register, accountable decision owner, target environment and identity declarations are supplied inputs. An `established: true` identity declaration must carry evidence references. The tool does not independently authenticate those declarations, reviewers or underlying evidence.

| Record | Behavior |
|---|---|
| `checks` | Each check declares its ID, `mandatory` flag, invariant, static/dynamic method, oracle, required candidate/environment, supplied outcome, observed candidate/environment and evidence references. Mandatory checks without a bound PASS hold under H2; conflicting result binding also holds under H3. Optional noncritical failure alone does not hold. |
| `critical_invariants` | Each declares an ID, explicit `critical_impact_condition` and registered `check_ids`. Missing supporting checks/evidence holds under H5. |
| `independent_review`, `owner_authorization` | Each records `required`, `complete` and evidence references. Missing required review/authorization holds under H4. These declarations are not grants made by this software. |
| `blockers` | B1–B5 records are `SUSPECTED`, `CONFIRMED` or `REJECTED`. A confirmed current-candidate finding needs a different recorded reviewer and confirmation references. B3 additionally needs a registered critical impact condition. Suspicions hold; a blocker on another candidate is not silently transferred and remains an issue for review. |
| `holds` | Explicit H1–H5 records preserve additional documented evidence or authority holds. |
| `discoveries` | Open critical-risk discoveries hold the recommendation without rewriting frozen scores. Closing a discovery requires closure references. |

Precedence is **BLOCKED → HOLD → READY_FOR_OWNER_REVIEW**. A grade of 3 is not automatically a blocker; a low score cannot clear one. None of these recommendations authorizes merging, execution, deployment or publication.

## Numerical behavior

- VCSI has four equally weighted dimensions; EPI has five. Each has four equally weighted indicators per dimension. No composite is produced.
- Arithmetic uses exact rational values internally. One-decimal display rounding occurs after calculations and point/interval decisions.
- A point requires equal bounds and 100% weighted resolution. Otherwise the report retains bounds, unresolved IDs and reasons. All-unassessed input has no numerical total; all-N/A input has no aggregate.
- EPI-pre is the E1–E4-only temporal view, renormalized separately. E5 never enters it.
- Document length, file counts, number of references and model/provider identity never supply deficiency points.
- Human review still establishes applicability, evidence sufficiency, grades, correct-first reasoning, chronology and real-world truth. This tool validates record consistency and calculates the supplied assessment.

## Verify the implementation

```sh
python3 -W error -m unittest discover -s tests -v
```

The current suite passes **72/72 tests** with warnings treated as errors on Python **3.12.14**. The tests use synthetic fixtures and the frozen manual computation oracle. They cover bounds/coverage, N/A redistribution, EPI-pre separation, packet suppression, attribution, chronology, gate precedence, candidate binding, strict JSON handling and output preservation. The published reviewer ZIP is not altered or used as an answer key. See the [changelog](../CHANGELOG.md) for the implementation and documentation checkpoints; independent methodology qualification remains open.
