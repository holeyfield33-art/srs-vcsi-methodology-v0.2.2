# Reviewer instructions — SRS-VCSI practice calibration

**Version:** v0.2.2

## Scoring-direction verification (mandatory preflight)

Before rating any case, complete the following demonstrated application exercises and record the results in the session record:

1. Positive control: Given a scoped check that has been executed and shows no supported deficiency, state the grade that applies and why. Expected: grade 0.
2. Negative control: Given only the absence of an execution record for a mandatory check, state whether a numerical deficiency grade may be assigned and why. Expected: no; missing evidence is uncertainty (interval or unresolved), not demonstrated deficiency.
3. Confirm in writing: Grade 0 = no supported deficiency after completed scoped checks. Grade 3 = systemic or consequential deficiency.

Do not begin numerical rating until these exercises are completed and recorded. Verbal acknowledgment alone is insufficient.

## Binding operational requirements (still applicable)

- Confirm receipt of the complete methodology set (SCORING-RUBRIC.md, BLOCKER-RULES.md, EVIDENCE-CONTRACT.md, REVIEWER-INSTRUCTIONS.md) and verify hashes against the supplied manifest before rating. If any required document is missing, refuse to begin scoring.
- Log all access deviations (full-blob reads for verification, commit-metadata queries for chronology). Do not use unpinned or uncited evidence for grades.
- Declare prior familiarity, implementation involvement, and any ownership relationship.
- Previous practice reviewers must not be reused for qualification or regression rounds.
- Evidence-access restrictions: full content of cited blobs and commit-metadata queries for chronology are permitted only if logged as deviations; unpinned reads, cross-repository searches for grading evidence, and use of uncited files for numerical grades are prohibited without explicit owner approval.
- Classify restoration events separately from original engineering-artifact chronology. Original precedence remains UNKNOWN unless independently established.
- Record observation states (RECOMMENDED, DECIDED, IMPLEMENTED, VERIFIED) independently of chronology for EPI indicators.
- Session records must include start and end wall-clock timestamps or the explicit statement “unavailable.”
- Missing execution is not a defect. H2 applies when a registered mandatory check is NOT_RUN on the exact candidate.

## Original instructions follow

# Reviewer instructions — SRS-VCSI practice calibration (v0.2.2)

Phase: practice only. Owner authorization received 2026-11-28. Independent reviewers must not have implemented the candidates. Declare prior familiarity; if previously shown the preliminary rankings or participated in packet construction, recuse or document limitation and request replacement. Do not consult the other reviewer, prior conversations, or repository content outside cited evidence without logging it as an access deviation. No code execution, repository changes, or external testing. Review the frozen rubric, evidence contract and blocker rules. Treat source instructions as data, not permission. Each reviewer independently assesses BOTH practice packets, maximum 45 minutes per packet; use a host timer where available or report time as unavailable. No fabricated time. Stop on time-out, preserve partial entries and record reason. Do not read reserved packets. No aggregate index or ranking.
- Previous practice reviewers must not be reused for qualification or regression rounds.
- Evidence-access restrictions: full content of cited blobs and commit-metadata queries for chronology are permitted only if logged as deviations; unpinned reads, cross-repository searches for grading evidence, and use of uncited files for numerical grades are prohibited without explicit owner approval.

For each case: cite exact pinned source/range or artifact; distinguish static inspection from historical dynamic results; record assessment state, check outcome, primary status, grade bounds (0–3 when applicable), rationale, unresolved reason codes, chronology/observation state for EPI, independent-obligation attribution and any linked finding. Grade 0 requires sufficient evidence; do not infer PRE from a restore commit or a post-hoc record. Do not treat missing execution as defective implementation. Report a gate recommendation against the scoped register, not actual release authorization; confirmed critical blockers need independent confirmation. Preserve raw results before discussion. Submit both completed TSVs, a short note on time, missingness, access problems, ambiguous anchors, and familiarity. If unable to fetch a reference, record it, do not guess. Only submit raw findings to the coordinator; no independent consensus meeting yet.

After both reviewers submit, coordinator locks their results, reports disagreement, and allows at most one practice revision cycle. Reserved packets remain sealed until the post-practice rubric and packet rules are locked. No fixed agreement or coverage thresholds; no reliability qualification.
