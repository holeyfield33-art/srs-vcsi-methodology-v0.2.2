"""Render the same validated result as portable JSON or Markdown."""
import html
import json


def as_json(result):
    return json.dumps(result, ensure_ascii=False, allow_nan=False, indent=2) + "\n"


def escaped(value):
    value = html.escape(str(value), quote=False).replace("\\", "\\\\")
    for char in "`|*_[]":
        value = value.replace(char, "\\" + char)
    return value.replace("\r", " ").replace("\n", " / ").replace("\t", " ")


def bounds(item):
    if item["point"] is not None:
        return f"{item['point']:.1f}"
    if item["lower"] is not None:
        return f"[{item['lower']:.1f}, {item['upper']:.1f}]"
    return "Suppressed for packet" if item["status"] == "PACKET_ONLY" else "N/A" if item["status"] == "NOT_APPLICABLE" else "Not assessed"


def as_markdown(result):
    gate = result["gate"]
    lines = ["# VCSI assessment report", "", "**Recommendation: " + gate["recommendation"] + "**", "",
             "This recommendation grants no merge, execution or release authority.", "",
             "- Assessment: " + escaped(result["assessment_id"]),
             "- Scope: " + escaped(result["scope_id"]) + " (" + escaped(result["scope_kind"]) + ")",
             "- Candidate: `" + result["candidate_sha"] + "`",
             "- Supplied reviewer: " + escaped(result["reviewer_id"]),
             "- Methodology: " + result["methodology_version"] + "; tool: " + result["tool_version"], "",
             "| Measure | State | Deficiency bounds / point | Resolved evidence |",
             "|---|---|---|---|"]
    labels = {"vcsi": "VCSI", "epi": "EPI", "epi_pre": "EPI-pre (E1–E4 view)"}
    for key, label in labels.items():
        item = result["indices"][key]
        coverage = "Not computed" if item["evidence_coverage_percent"] is None else f"{item['evidence_coverage_percent']:.1f}%"
        lines.append(f"| {label} | {item['status']} | {bounds(item)} | {coverage} |")
    lines += ["", "Lower values mean fewer supported deficiencies. An interval has no midpoint rating. Evidence coverage is scope-relative resolution, not a probability or a safety guarantee. VCSI and EPI are not combined.", "", "## Gate evidence", ""]
    if gate["confirmed_blockers"]:
        lines.append("Confirmed blocker records: " + ", ".join(escaped(x) for x in gate["confirmed_blockers"]) + ".")
    for h in gate["holds"]:
        lines.append("- " + h["rule_id"] + ": " + escaped(h["reason"]))
    if not gate["confirmed_blockers"] and not gate["holds"]:
        lines.append("The supplied gate records establish no open hold or confirmed blocker. Owner review remains required.")
    if gate["checks"]:
        lines += ["", "| Check | Mandatory | Method | Supplied outcome | Candidate | Evidence |", "|---|---|---|---|---|---|"]
        for c in gate["checks"]:
            lines.append("| " + " | ".join(escaped(x) for x in [c["id"], c["mandatory"], c["method"], c["outcome"], c["candidate_sha"] or "Unknown", "; ".join(c["evidence_refs"]) or "Missing"]) + " |")
    for b in gate["blocker_records"]:
        lines += ["", "### " + escaped(b["id"]) + " — " + b["rule_id"] + " (" + b["status"] + ")", "",
                  escaped(b["rationale"]), "", "Evidence: " + "; ".join(escaped(x) for x in b["evidence_refs"]),
                  "", "Recorded independent reviewer: " + escaped(b["independent_reviewer_id"] or "Unavailable") +
                  "; confirmation: " + "; ".join(escaped(x) for x in b["confirmation_refs"])]
    for d in gate["discovery_records"]:
        lines += ["", "Discovery " + escaped(d["id"]) + " (" + d["status"] + "): " + escaped(d["reason"])]
    lines += ["", "## Indicator records", "", "| Indicator | Assessment | Primary status | Grade bounds | Unresolved reasons | Chronology / observation | Evidence |", "|---|---|---|---|---|---|---|"]
    for row in result["indicators"]:
        grade = "N/A" if row["assessment_state"] == "NOT_APPLICABLE" else "Not assessed" if row["grade_lower"] is None else f"[{row['grade_lower']}, {row['grade_upper']}]"
        temporal = (row.get("chronology", "UNKNOWN") + " / " + (row.get("observation_state") or "Unspecified")) if row["indicator_id"].startswith("E") else "N/A"
        cells = [row["indicator_id"], row["assessment_state"], row["primary_status"], grade,
                 ", ".join(row["unresolved_reason_codes"]) or "None", temporal, "; ".join(row["evidence_refs"]) or "None"]
        lines.append("| " + " | ".join(escaped(x) for x in cells) + " |")
    for row in result["indicators"]:
        if row.get("rationale") or row.get("applicability_reason"):
            lines += ["", "### " + row["indicator_id"], "", escaped(row.get("rationale") or row["applicability_reason"])]
            if row.get("upper_bound_justification"):
                lines += ["", "Upper-bound justification: " + escaped(row["upper_bound_justification"])]
            for key in ["decision_ref", "implementation_ref", "ordering_basis", "linkage_ref"]:
                if row.get(key):
                    lines += ["", key.replace("_", " ").capitalize() + ": " + escaped(row[key])]
    if result["findings"]:
        lines += ["", "## Supplied findings", ""]
    for f in result["findings"]:
        lines += ["### " + escaped(f["id"]) + " — " + f["primary_indicator"], "",
                  "Episode: " + escaped(f["episode_id"]) + "; supported grade: " + str(f["supported_grade"]), "",
                  "Observed: " + escaped(f["observed_behavior"]), "", "Expected: " + escaped(f["expected_behavior"]),
                  "", "Materiality: " + escaped(f["materiality"]), "",
                  "Evidence: " + "; ".join(escaped(x) for x in f["evidence_refs"])]
        for key in ["independent_obligation_justification", "correct_first_justification"]:
            if f.get(key):
                lines += ["", key.replace("_", " ").capitalize() + ": " + escaped(f[key])]
        lines.append("")
    lines += ["", "## Limits", ""] + ["- " + text for text in result["limitations"]]
    return "\n".join(lines) + "\n"
