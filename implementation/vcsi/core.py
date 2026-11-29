"""Validate supplied assessments and compute bounds; never infer grades."""
from fractions import Fraction
import re

from . import __version__

METHODOLOGY_VERSION = "v0.2.2"
RUBRIC_SHA256 = "4c9463b76af375e02a9cce94a0f836dabb57edc85a77d46f415813fcf12420f5"
VCSI_IDS = tuple(f"V{d}.{i}" for d in range(1, 5) for i in range(1, 5))
EPI_IDS = tuple(f"E{d}.{i}" for d in range(1, 6) for i in range(1, 5))
IDS = VCSI_IDS + EPI_IDS
STATES = {"NOT_ASSESSED", "NOT_APPLICABLE", "ASSESSED_PARTIAL", "ASSESSED_COMPLETE"}
OUTCOMES = {"NOT_RUN", "PASS", "FAIL", "INCOMPLETE", "UNKNOWN", "NOT_APPLICABLE"}
REASONS = {"UNINSPECTED", "SCOPE_PARTIAL", "EXECUTION_NOT_RUN", "EXECUTION_UNKNOWN",
           "RESULT_INCOMPLETE", "DECISION_NOT_OBSERVED", "CHRONOLOGY_UNKNOWN",
           "LINKAGE_UNKNOWN", "CAPTURE_GAP", "CONTRADICTORY_EVIDENCE"}
CONTEXT_KEYS = {"candidate", "evidence_integrity", "scope", "environment"}


class ValidationError(ValueError):
    """An input cannot safely be interpreted under the frozen rules."""


def need(condition, message):
    if not condition:
        raise ValidationError(message)


def obj(value, name, allowed, required=()):
    need(type(value) is dict, f"{name}: expected an object")
    need(not set(value) - set(allowed), f"{name}: unknown fields {sorted(set(value) - set(allowed))}")
    need(not set(required) - set(value), f"{name}: missing fields {sorted(set(required) - set(value))}")
    return value


def text(value, name, optional=False):
    if optional and value is None:
        return None
    need(type(value) is str and bool(value.strip()), f"{name}: expected nonempty text")
    need(not any(ord(c) < 32 and c not in "\n\t" for c in value), f"{name}: control character")
    need(not any(0xD800 <= ord(c) <= 0xDFFF for c in value), f"{name}: malformed Unicode")
    return value


def boolean(value, name):
    need(type(value) is bool, f"{name}: expected a boolean")
    return value


def sequence(value, name):
    need(type(value) is list, f"{name}: expected an array")
    return value


def strings(value, name):
    values = sequence(value, name)
    for i, item in enumerate(values):
        text(item, f"{name}[{i}]")
    need(len(values) == len(set(values)), f"{name}: duplicate values")
    return list(values)


def sha(value, name, optional=False):
    if optional and value is None:
        return None
    need(type(value) is str and re.fullmatch(r"[0-9a-f]{40}", value) is not None,
         f"{name}: expected a full lowercase 40-character Git commit SHA")
    return value


def grade(value, name):
    need(type(value) is int and 0 <= value <= 3, f"{name}: expected an integer from 0 to 3")
    return value


def one_decimal(value):
    """Round an exact nonnegative rational once, half up, for display."""
    scaled = value * 10
    rounded = (2 * scaled.numerator + scaled.denominator) // (2 * scaled.denominator)
    return rounded / 10


def attestation(value, name):
    obj(value, name, {"required", "complete", "evidence_refs"}, {"required", "complete", "evidence_refs"})
    boolean(value["required"], name + ".required")
    boolean(value["complete"], name + ".complete")
    refs = strings(value["evidence_refs"], name + ".evidence_refs")
    need(not value["complete"] or refs, name + ": completion requires evidence references")


def validate_gate(gate, candidate, reviewer):
    required = {"register_frozen", "decision_owner", "target_environment", "identity",
                "independent_review", "owner_authorization", "checks", "critical_invariants",
                "blockers", "holds", "discoveries"}
    obj(gate, "gate", required, required)
    boolean(gate["register_frozen"], "gate.register_frozen")
    text(gate["decision_owner"], "gate.decision_owner", optional=True)
    text(gate["target_environment"], "gate.target_environment")
    obj(gate["identity"], "gate.identity", CONTEXT_KEYS, CONTEXT_KEYS)
    for key, item in gate["identity"].items():
        name = "gate.identity." + key
        obj(item, name, {"established", "evidence_refs"}, {"established", "evidence_refs"})
        boolean(item["established"], name + ".established")
        refs = strings(item["evidence_refs"], name + ".evidence_refs")
        need(not item["established"] or refs, name + ": established identity requires evidence references")
    for key in ["independent_review", "owner_authorization"]:
        attestation(gate[key], "gate." + key)
    checks = {}
    fields = {"id", "mandatory", "invariant_id", "method", "oracle", "required_candidate_sha",
              "required_environment", "outcome", "candidate_sha", "environment", "evidence_refs"}
    for c in sequence(gate["checks"], "gate.checks"):
        obj(c, "check", fields, fields)
        cid = text(c["id"], "check.id")
        need(cid not in checks, "Duplicate check: " + cid)
        boolean(c["mandatory"], cid + ".mandatory")
        text(c["invariant_id"], cid + ".invariant_id")
        need(type(c["method"]) is str and c["method"] in {"static", "dynamic"}, cid + ": method must be static or dynamic")
        text(c["oracle"], cid + ".oracle", optional=True)
        sha(c["required_candidate_sha"], cid + ".required_candidate_sha", optional=True)
        sha(c["candidate_sha"], cid + ".candidate_sha", optional=True)
        text(c["required_environment"], cid + ".required_environment", optional=True)
        text(c["environment"], cid + ".environment", optional=True)
        need(type(c["outcome"]) is str and c["outcome"] in OUTCOMES, cid + ": invalid check outcome")
        strings(c["evidence_refs"], cid + ".evidence_refs")
        checks[cid] = c
    invariants = {}
    for item in sequence(gate["critical_invariants"], "gate.critical_invariants"):
        obj(item, "critical invariant", {"id", "critical_impact_condition", "check_ids"},
            {"id", "critical_impact_condition", "check_ids"})
        iid = text(item["id"], "invariant.id")
        need(iid not in invariants, "Duplicate critical invariant: " + iid)
        text(item["critical_impact_condition"], iid + ".critical_impact_condition")
        for cid in strings(item["check_ids"], iid + ".check_ids"):
            need(cid in checks, iid + ": unknown check " + cid)
            need(checks[cid]["invariant_id"] == iid, iid + ": check is bound to a different invariant")
        invariants[iid] = item
    bids = set()
    for b in sequence(gate["blockers"], "gate.blockers"):
        fields = {"id", "rule_id", "status", "invariant_id", "candidate_sha", "environment",
                  "evidence_refs", "rationale", "independent_reviewer_id", "confirmation_refs"}
        obj(b, "blocker", fields, fields)
        bid = text(b["id"], "blocker.id")
        need(bid not in bids, "Duplicate blocker: " + bid)
        bids.add(bid)
        need(type(b["rule_id"]) is str and b["rule_id"] in {"B1", "B2", "B3", "B4", "B5"}, bid + ": invalid B rule")
        need(type(b["status"]) is str and b["status"] in {"SUSPECTED", "CONFIRMED", "REJECTED"}, bid + ": invalid blocker status")
        text(b["invariant_id"], bid + ".invariant_id")
        sha(b["candidate_sha"], bid + ".candidate_sha")
        text(b["environment"], bid + ".environment")
        need(strings(b["evidence_refs"], bid + ".evidence_refs"), bid + ": evidence is required")
        text(b["rationale"], bid + ".rationale")
        text(b["independent_reviewer_id"], bid + ".independent_reviewer_id", optional=True)
        strings(b["confirmation_refs"], bid + ".confirmation_refs")
        if b["status"] == "CONFIRMED":
            need(b["independent_reviewer_id"] and b["independent_reviewer_id"] != reviewer and b["confirmation_refs"],
                 bid + ": confirmed blockers require a different reviewer and confirmation evidence")
            if b["rule_id"] == "B3":
                need(b["invariant_id"] in invariants, bid + ": B3 requires a registered critical impact condition")
    for h in sequence(gate["holds"], "gate.holds"):
        obj(h, "hold", {"rule_id", "reason", "evidence_refs"}, {"rule_id", "reason", "evidence_refs"})
        need(type(h["rule_id"]) is str and h["rule_id"] in {"H1", "H2", "H3", "H4", "H5"}, "Invalid H rule")
        text(h["reason"], "hold.reason")
        strings(h["evidence_refs"], "hold.evidence_refs")
    dids = set()
    for d in sequence(gate["discoveries"], "gate.discoveries"):
        obj(d, "discovery", {"id", "status", "reason", "evidence_refs", "closure_refs"},
            {"id", "status", "reason", "evidence_refs", "closure_refs"})
        did = text(d["id"], "discovery.id")
        need(did not in dids, "Duplicate discovery: " + did)
        dids.add(did)
        need(type(d["status"]) is str and d["status"] in {"OPEN", "CLOSED"}, did + ": invalid discovery status")
        text(d["reason"], did + ".reason")
        strings(d["evidence_refs"], did + ".evidence_refs")
        refs = strings(d["closure_refs"], did + ".closure_refs")
        need(d["status"] != "CLOSED" or refs, did + ": closure requires evidence")
    return checks


def bound_check(check, candidate, environment):
    return (check["candidate_sha"] == candidate == check["required_candidate_sha"] and
            check["environment"] == environment == check["required_environment"] and
            check["oracle"] is not None and bool(check["evidence_refs"]))


def validate_findings(values):
    findings = {}
    required = {"id", "episode_id", "primary_indicator", "supported_grade", "requirement_id",
                "observed_behavior", "expected_behavior", "materiality", "evidence_refs"}
    optional = {"independent_obligation_justification", "correct_first_justification"}
    for f in sequence(values, "findings"):
        obj(f, "finding", required | optional, required)
        fid = text(f["id"], "finding.id")
        need(fid not in findings, "Duplicate finding: " + fid)
        for key in ["episode_id", "requirement_id", "observed_behavior", "expected_behavior", "materiality"]:
            text(f[key], fid + "." + key)
        need(type(f["primary_indicator"]) is str and f["primary_indicator"] in IDS, fid + ": unknown indicator")
        need(grade(f["supported_grade"], fid + ".supported_grade") > 0, fid + ": findings must describe a supported deficiency")
        need(strings(f["evidence_refs"], fid + ".evidence_refs"), fid + ": evidence is required")
        for key in optional:
            if key in f:
                text(f[key], fid + "." + key)
        findings[fid] = dict(f)
    groups = {}
    for f in findings.values():
        groups.setdefault((f["primary_indicator"][0], f["episode_id"]), []).append(f)
    for items in groups.values():
        if len({f["primary_indicator"] for f in items}) > 1:
            need(all(f.get("independent_obligation_justification") and f.get("correct_first_justification") for f in items),
                 "Repeated episode across indicators requires independent-obligation and correct-first justifications")
    return findings


def unrated(iid):
    record = {"indicator_id": iid, "assessment_state": "NOT_ASSESSED", "grade_lower": None,
            "grade_upper": None, "rationale": None, "evidence_refs": [], "check_ids": [],
            "finding_ids": [], "unresolved_reason_codes": ["UNINSPECTED"]}
    if iid.startswith("E"):
        record.update(chronology="UNKNOWN", observation_state=None, chronology_basis_kind="unknown")
    return record


def validate_ratings(values, findings, checks, candidate, environment):
    ratings, used = {}, set()
    fields = {"indicator_id", "assessment_state", "grade_lower", "grade_upper", "rationale", "evidence_refs",
              "check_ids", "finding_ids", "unresolved_reason_codes", "applicability_reason", "upper_bound_justification",
              "chronology", "observation_state", "decision_ref", "implementation_ref", "ordering_basis", "linkage_ref",
              "chronology_basis_kind"}
    for row in sequence(values, "indicators"):
        obj(row, "indicator", fields, {"indicator_id", "assessment_state"})
        iid = row["indicator_id"]
        need(type(iid) is str and iid in IDS, "Unknown indicator ID")
        need(iid not in ratings, "Duplicate indicator: " + iid)
        r = {**unrated(iid), **row}
        state = r["assessment_state"]
        need(type(state) is str and state in STATES, iid + ": unknown assessment state")
        for key in ["evidence_refs", "check_ids", "finding_ids", "unresolved_reason_codes"]:
            strings(r[key], iid + "." + key)
        need(set(r["unresolved_reason_codes"]) <= REASONS, iid + ": unknown unresolved reason code")
        for key in ["rationale", "applicability_reason", "upper_bound_justification", "decision_ref", "implementation_ref", "ordering_basis", "linkage_ref"]:
            if key in r:
                text(r[key], iid + "." + key, optional=True)
        for cid in r["check_ids"]:
            need(cid in checks, iid + ": unknown check " + cid)
        for fid in r["finding_ids"]:
            need(fid in findings, iid + ": unknown finding " + fid)
            need(findings[fid]["primary_indicator"] == iid, iid + ": finding belongs to another primary indicator")
            used.add(fid)
        if state in {"NOT_ASSESSED", "NOT_APPLICABLE"}:
            need(r["grade_lower"] is None and r["grade_upper"] is None,
                 iid + ": unassessed/excluded indicators must have null grades")
            need(not r["finding_ids"], iid + ": a known deficiency cannot be hidden as unassessed or N/A")
            if state == "NOT_APPLICABLE":
                need(r.get("applicability_reason"), iid + ": N/A requires an applicability reason")
                r["unresolved_reason_codes"] = []
        else:
            low, high = grade(r["grade_lower"], iid + ".grade_lower"), grade(r["grade_upper"], iid + ".grade_upper")
            need(low <= high, iid + ": lower bound exceeds upper bound")
            need(r["rationale"] and r["evidence_refs"], iid + ": assessed grades require rationale and evidence")
            supported = max((findings[f]["supported_grade"] for f in r["finding_ids"]), default=0)
            need(low == supported, iid + ": lower bound must retain the highest linked supported deficiency")
            if state == "ASSESSED_COMPLETE":
                need(low == high and not r["unresolved_reason_codes"], iid + ": complete assessment requires equal bounds and no unresolved reasons")
                if low == 0:
                    need(r["check_ids"] and all(checks[c]["outcome"] == "PASS" and bound_check(checks[c], candidate, environment) for c in r["check_ids"]),
                         iid + ": grade 0 requires completed, oracle-backed scoped checks on the candidate/environment")
            else:
                need(r["unresolved_reason_codes"], iid + ": partial assessment requires unresolved reason codes")
                need(high == 3 or r.get("upper_bound_justification"), iid + ": narrowing an unresolved upper bound requires justification")
        if iid.startswith("E"):
            chronology = r.get("chronology", "UNKNOWN")
            observation = r.get("observation_state")
            basis = r.get("chronology_basis_kind", "unknown")
            need(type(chronology) is str and chronology in {"PRE", "CONCURRENT", "POST", "UNKNOWN", "N/A"}, iid + ": invalid chronology")
            need(observation is None or (type(observation) is str and observation in {"RECOMMENDED", "DECIDED", "IMPLEMENTED", "VERIFIED"}), iid + ": invalid observation state")
            need(type(basis) is str and basis in {"git_ancestry", "host_trace", "external_timestamp", "git_timestamps", "restoration", "unknown"}, iid + ": invalid chronology basis")
            if chronology == "PRE":
                need(basis not in {"restoration", "git_timestamps", "unknown"} and r.get("ordering_basis"),
                     iid + ": restore events or Git dates alone do not establish original PRE chronology")
            if iid[1] in "1234" and state == "ASSESSED_COMPLETE" and r["grade_lower"] == 0:
                need(chronology == "PRE" and observation in {"DECIDED", "IMPLEMENTED", "VERIFIED"} and
                     all(r.get(k) for k in ["decision_ref", "implementation_ref", "ordering_basis", "linkage_ref"]),
                     iid + ": EPI-pre grade 0 requires PRE decision/use evidence; a recommendation alone is insufficient")
            r.update(chronology=chronology, observation_state=observation, chronology_basis_kind=basis)
        ratings[iid] = r
    need(set(findings) == used, "Every finding must be linked to its primary indicator")
    return [ratings.get(iid, unrated(iid)) for iid in IDS]


def primary_status(r):
    state = r["assessment_state"]
    if state in {"NOT_APPLICABLE", "NOT_ASSESSED"}:
        return state
    if r["grade_lower"] > 0:
        return "FAIL"
    if state == "ASSESSED_COMPLETE":
        return "PASS"
    if set(r["unresolved_reason_codes"]) == {"EXECUTION_NOT_RUN"}:
        return "NOT_RUN"
    return "INCOMPLETE"


def index_result(rows, ids, packet):
    selected = [r for r in rows if r["indicator_id"] in ids]
    applicable = [r for r in selected if r["assessment_state"] != "NOT_APPLICABLE"]
    open_ids = [r["indicator_id"] for r in applicable if r["assessment_state"] != "ASSESSED_COMPLETE"]
    result = {"status": "NOT_ASSESSED", "lower": None, "upper": None, "point": None,
              "evidence_coverage_percent": 0.0, "applicable_indicators": len(applicable),
              "excluded_indicators": len(selected) - len(applicable), "open_indicators": open_ids, "dimensions": []}
    if packet:
        return {**result, "status": "PACKET_ONLY", "evidence_coverage_percent": None,
                "note": "Calibration packets are indicator-level only; no index aggregate or coverage qualification."}
    if not applicable:
        return {**result, "status": "NOT_APPLICABLE", "note": "All indicators excluded with reasons; no aggregate."}
    if not any(r["assessment_state"] in {"ASSESSED_PARTIAL", "ASSESSED_COMPLETE"} for r in applicable):
        return result
    dimensions = {}
    for r in applicable:
        dimensions.setdefault(r["indicator_id"].split(".")[0], []).append(r)
    weight = Fraction(100, len(dimensions))
    low = high = coverage = Fraction(0)
    for did, entries in dimensions.items():
        lo = sum(r["grade_lower"] if r["grade_lower"] is not None else 0 for r in entries)
        hi = sum(r["grade_upper"] if r["grade_upper"] is not None else 3 for r in entries)
        resolved = sum(r["assessment_state"] == "ASSESSED_COMPLETE" for r in entries)
        dlo, dhi = weight * Fraction(lo, 3 * len(entries)), weight * Fraction(hi, 3 * len(entries))
        dcov = weight * Fraction(resolved, len(entries))
        low, high, coverage = low + dlo, high + dhi, coverage + dcov
        result["dimensions"].append({"dimension_id": did, "normalized_weight": one_decimal(weight),
            "applicable_indicators": len(entries), "resolved_indicators": resolved,
            "contribution_lower": one_decimal(dlo), "contribution_upper": one_decimal(dhi),
            "resolution_percent": one_decimal(Fraction(100 * resolved, len(entries)))})
    point = low == high and coverage == 100
    result.update(status="POINT" if point else "INTERVAL", lower=one_decimal(low), upper=one_decimal(high),
                  point=one_decimal(low) if point else None, evidence_coverage_percent=one_decimal(coverage))
    return result


def gate_result(gate, candidate):
    holds = [dict(h) for h in gate["holds"]]
    blocked, suspected, failed = [], [], []
    def hold(rule, reason):
        holds.append({"rule_id": rule, "reason": reason, "evidence_refs": []})
    if not gate["register_frozen"]:
        hold("H3", "Target gate register is not declared frozen.")
    for key in sorted(CONTEXT_KEYS):
        if not gate["identity"][key]["established"]:
            hold("H3", key + " identity/evidence requirements are not established.")
    if gate["decision_owner"] is None:
        hold("H4", "Decision owner is missing.")
    for name in ["independent_review", "owner_authorization"]:
        item = gate[name]
        if item["required"] and not item["complete"]:
            hold("H4", "Required " + name.replace("_", " ") + " is missing.")
    environment = gate["target_environment"]
    for check in gate["checks"]:
        if check["mandatory"]:
            binding = bound_check(check, candidate, environment)
            if check["outcome"] != "PASS" or not binding:
                failed.append(check["id"])
                hold("H2", "Mandatory check " + check["id"] + " lacks a candidate-bound PASS with its required oracle and environment.")
            if check["outcome"] in {"PASS", "FAIL"} and not binding:
                hold("H3", "Reported result for " + check["id"] + " has incomplete or conflicting candidate/environment/evidence binding.")
    checks = {c["id"]: c for c in gate["checks"]}
    for invariant in gate["critical_invariants"]:
        if not invariant["check_ids"] or any(checks[c]["outcome"] != "PASS" or not bound_check(checks[c], candidate, environment) for c in invariant["check_ids"]):
            hold("H5", "Critical invariant " + invariant["id"] + " lacks sufficient registered check evidence.")
    for b in gate["blockers"]:
        if b["status"] == "REJECTED":
            continue
        if b["candidate_sha"] != candidate or b["environment"] != environment:
            hold("H1", "Finding " + b["id"] + " needs assessment for the current candidate/environment.")
            hold("H3", "Finding " + b["id"] + " is bound to another candidate/environment; it was not transferred.")
            suspected.append(b["id"])
        elif b["status"] == "CONFIRMED":
            blocked.append(b["id"])
        else:
            suspected.append(b["id"])
            hold("H1", "Critical finding " + b["id"] + " awaits independent confirmation.")
    for d in gate["discoveries"]:
        if d["status"] == "OPEN":
            hold("H1", "New critical-risk discovery " + d["id"] + " remains open; frozen scores are unchanged.")
    return {"recommendation": "BLOCKED" if blocked else "HOLD" if holds else "READY_FOR_OWNER_REVIEW",
            "confirmed_blockers": blocked, "suspected_findings": suspected,
            "unmet_mandatory_checks": failed, "holds": holds,
            "decision_owner": gate["decision_owner"], "target_environment": environment,
            "checks": gate["checks"], "critical_invariants": gate["critical_invariants"],
            "blocker_records": gate["blockers"], "discovery_records": gate["discoveries"],
            "identity_declarations": gate["identity"], "independent_review": gate["independent_review"],
            "owner_authorization": gate["owner_authorization"],
            "authority": "Recommendation for the declared scope only; never merge, execution or release permission."}


def assess(data):
    fields = {"schema_version", "methodology_version", "assessment_id", "scope_id", "scope_kind",
              "candidate_sha", "reviewer_id", "indicators", "findings", "gate"}
    obj(data, "assessment", fields, fields)
    need(type(data["schema_version"]) is int and data["schema_version"] == 1, "Unsupported schema_version")
    need(data["methodology_version"] == METHODOLOGY_VERSION, "Only frozen methodology v0.2.2 is supported")
    for key in ["assessment_id", "scope_id", "reviewer_id"]:
        text(data[key], key)
    candidate = sha(data["candidate_sha"], "candidate_sha")
    need(type(data["scope_kind"]) is str and data["scope_kind"] in {"whole_repository", "change_slice", "calibration_packet"}, "Invalid scope_kind")
    checks = validate_gate(data["gate"], candidate, data["reviewer_id"])
    findings = validate_findings(data["findings"])
    rows = validate_ratings(data["indicators"], findings, checks, candidate, data["gate"]["target_environment"])
    packet = data["scope_kind"] == "calibration_packet"
    indices = {"vcsi": index_result(rows, VCSI_IDS, packet), "epi": index_result(rows, EPI_IDS, packet),
               "epi_pre": index_result(rows, EPI_IDS[:16], packet)}
    return {"schema_version": 1, "tool_version": __version__, "methodology_version": METHODOLOGY_VERSION,
            "rubric_sha256": RUBRIC_SHA256, **{k: data[k] for k in ["assessment_id", "scope_id", "scope_kind", "candidate_sha", "reviewer_id"]},
            "indices": indices, "indicators": [{**r, "primary_status": primary_status(r)} for r in rows],
            "findings": list(findings.values()), "gate": gate_result(data["gate"], candidate),
            "limitations": ["Calculates supplied human/reviewer assessments; does not inspect code, independently verify evidence, or infer grades.",
                            "VCSI and EPI are separate; EPI-pre is an E1–E4 temporal view, not a third index or a composite.",
                            "The methodology is a frozen research candidate; implementation tests do not establish detection reliability or commercial qualification.",
                            "Applicability and gate attestations are supplied declarations, not independently verified facts."]}


def template(candidate, scope_id="assessment", scope_kind="change_slice"):
    sha(candidate, "candidate_sha")
    text(scope_id, "scope_id")
    need(scope_kind in {"whole_repository", "change_slice", "calibration_packet"}, "Invalid scope_kind")
    return {"schema_version": 1, "methodology_version": METHODOLOGY_VERSION, "assessment_id": scope_id,
            "scope_id": scope_id, "scope_kind": scope_kind, "candidate_sha": candidate,
            "reviewer_id": "unassigned", "indicators": [unrated(iid) for iid in IDS], "findings": [],
            "gate": {"register_frozen": False, "decision_owner": None, "target_environment": "local",
                     "identity": {key: {"established": False, "evidence_refs": []} for key in sorted(CONTEXT_KEYS)},
                     "independent_review": {"required": True, "complete": False, "evidence_refs": []},
                     "owner_authorization": {"required": True, "complete": False, "evidence_refs": []},
                     "checks": [], "critical_invariants": [], "blockers": [], "holds": [], "discoveries": []}}
