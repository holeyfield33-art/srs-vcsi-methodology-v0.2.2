"""Synthetic fixtures, never historical packet ratings or empirical evidence."""
from vcsi.core import EPI_IDS, VCSI_IDS, template

CANDIDATE = "a" * 40
OTHER = "b" * 40
REF = "synthetic-fixture: scoped oracle result (illustrative, not a real execution)"


def check(cid="SCOPED", outcome="PASS", mandatory=True):
    return {"id": cid, "mandatory": mandatory, "invariant_id": "SYNTHETIC-INVARIANT", "method": "static",
            "oracle": "Synthetic explicit oracle for these test records", "required_candidate_sha": CANDIDATE,
            "required_environment": "synthetic", "outcome": outcome, "candidate_sha": CANDIDATE,
            "environment": "synthetic", "evidence_refs": [REF] if outcome in {"PASS", "FAIL"} else []}


def clean():
    data = template(CANDIDATE, "SYNTHETIC-ONLY")
    data["reviewer_id"] = "synthetic-reviewer"
    data["indicators"] = []
    gate = data["gate"]
    gate.update(register_frozen=True, decision_owner="synthetic-owner", target_environment="synthetic")
    for item in gate["identity"].values():
        item.update(established=True, evidence_refs=[REF])
    for key in ["independent_review", "owner_authorization"]:
        gate[key].update(complete=True, evidence_refs=[REF])
    gate["checks"] = [check()]
    for iid in VCSI_IDS:
        set_grade(data, iid, 0)
    return data


def set_grade(data, iid, value, partial=False, upper=3):
    rows = data["indicators"]
    rows[:] = [r for r in rows if r["indicator_id"] != iid]
    data["findings"][:] = [f for f in data["findings"] if f["primary_indicator"] != iid]
    row = {"indicator_id": iid, "assessment_state": "ASSESSED_PARTIAL" if partial else "ASSESSED_COMPLETE",
           "grade_lower": value, "grade_upper": upper if partial else value,
           "rationale": "Synthetic case constructed to exercise arithmetic, not a project assessment.",
           "evidence_refs": [REF], "check_ids": ["SCOPED"], "finding_ids": [],
           "unresolved_reason_codes": ["SCOPE_PARTIAL"] if partial else []}
    if iid.startswith("E"):
        row.update(chronology="PRE" if iid[1] in "1234" else "POST", observation_state="DECIDED",
                   chronology_basis_kind="host_trace", decision_ref="synthetic:decision-event",
                   implementation_ref="synthetic:implementation-event", ordering_basis="Synthetic event 1 precedes event 2",
                   linkage_ref="synthetic:requirement-to-action")
    if value:
        fid = "F-" + iid
        row["finding_ids"] = [fid]
        data["findings"].append({"id": fid, "episode_id": "EP-" + iid, "primary_indicator": iid,
                                 "supported_grade": value, "requirement_id": "SYNTHETIC-REQ-" + iid,
                                 "observed_behavior": "Synthetic scoped deficiency for the declared ordinal anchor",
                                 "expected_behavior": "Synthetic obligation satisfied", "materiality": "Synthetic anchor " + str(value),
                                 "evidence_refs": [REF]})
    rows.append(row)
    return row


def unassess(data, iid):
    from vcsi.core import unrated
    data["indicators"][:] = [r for r in data["indicators"] if r["indicator_id"] != iid]
    data["findings"][:] = [f for f in data["findings"] if f["primary_indicator"] != iid]
    row = unrated(iid)
    data["indicators"].append(row)
    return row


def exclude(data, iid):
    row = unassess(data, iid)
    row.update(assessment_state="NOT_APPLICABLE", applicability_reason="Predeclared synthetic scope exclusion")
    return row


def epi_clean(data):
    for iid in EPI_IDS:
        set_grade(data, iid, 0)


def blocker(status="CONFIRMED", rule="B1"):
    return {"id": "SYNTHETIC-BLOCKER", "rule_id": rule, "status": status,
            "invariant_id": "SYNTHETIC-INVARIANT", "candidate_sha": CANDIDATE,
            "environment": "synthetic", "evidence_refs": [REF], "rationale": "Synthetic registered critical condition",
            "independent_reviewer_id": "different-synthetic-reviewer" if status == "CONFIRMED" else None,
            "confirmation_refs": ["synthetic:independent-confirmation"] if status == "CONFIRMED" else []}
