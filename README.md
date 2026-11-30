# VCSI — offline assessment reporting

VCSI turns a reviewer's evidence-backed assessment into score bounds, evidence coverage and a separate readiness recommendation. The Python CLI runs locally without third-party packages or network access. Reviewers supply the observations and grades; the tool checks record consistency and performs the calculations.

This repository contains **tool v0.1.0** and **frozen methodology v0.2.2**. The repository name refers to the methodology version. The tool is implemented and tested; the methodology remains a research candidate without independent qualification or measured detection reliability.

## Start here

Requires Python **3.11+**. Clone the repository or download and extract [the current source ZIP](https://github.com/holeyfield33-art/srs-vcsi-methodology-v0.2.2/archive/refs/heads/main.zip), then run:

```sh
git clone https://github.com/holeyfield33-art/srs-vcsi-methodology-v0.2.2.git
cd srs-vcsi-methodology-v0.2.2/implementation
python3 -m vcsi --version
python3 -m vcsi report examples/partial-assessment.json --format markdown
```

If you used the ZIP, open its extracted `implementation/` directory before running the Python commands. On Windows, use `py -3` in place of `python3`.

The partial example shows incomplete execution as uncertainty: VCSI **[0.0, 100.0]**, coverage **0.0%**, EPI unassessed and recommendation **HOLD**. Its references are synthetic. An unavailable test environment does not itself establish a product defect.

To start your own assessment, use the candidate's full lowercase Git commit SHA:

```sh
python3 -m vcsi template --candidate-sha FULL_40_CHARACTER_SHA --scope-id my-review --output assessment.json
# Fill in assessment.json using the schema and your retained evidence.
python3 -m vcsi report assessment.json --output report.json
python3 -m vcsi report assessment.json --format markdown --output report.md
```

Use new output filenames; the CLI refuses to overwrite existing files. Exit **0** means it produced a template/report, including HOLD or BLOCKED reports. Exit **2** means invalid input or an input/output error. Neither exit status grants release permission.

## What the report means

| Output | Meaning |
|---|---|
| VCSI | Implementation/verification bounds for 16 indicators across four dimensions |
| EPI | Separate process bounds for 20 indicators across five dimensions |
| EPI-pre | E1–E4 temporal view; E5 is excluded |
| Evidence coverage | Weighted resolution; partial evidence remains unresolved |
| Gate | BLOCKED, HOLD or READY_FOR_OWNER_REVIEW, evaluated separately from scores |

Index bounds use a 0–100 scale: lower values mean fewer supported deficiencies within the declared scope, not a probability of safety. The tool retains intervals when evidence is incomplete and produces no combined VCSI/EPI score. All-unassessed input has no numerical total. Calibration-packet scopes suppress aggregates and coverage. The tool does not scan repositories, infer AI authorship, execute evidence code, authenticate reviewers or establish that supplied evidence is true. A low score cannot clear a blocker.

## Guides and downloads

| Need | Start with |
|---|---|
| CLI commands, scoring behavior and limits | [Tool guide](implementation/README.md) |
| Exact JSON fields and incomplete execution | [Input schema and partial-assessment walkthrough](implementation/INPUT-SCHEMA.md) |
| Synthetic arithmetic example | [Input](implementation/examples/synthetic-assessment.json) and [rendered report](implementation/examples/synthetic-report.md) |
| Frozen rules and reviewer process | [Rubric](methodology-v0.2.2/SCORING-RUBRIC.md), [evidence contract](methodology-v0.2.2/EVIDENCE-CONTRACT.md), [blocker rules](methodology-v0.2.2/BLOCKER-RULES.md), [reviewer instructions](methodology-v0.2.2/REVIEWER-INSTRUCTIONS.md) |
| Independent offline review packet | [SRS-VCSI-005 instructions and verification](SRS-VCSI-005.md) · [download ZIP](srs-vcsi-005-offline-reviewer.zip?raw=true) |
| Original frozen v0.2.2 distribution | [Download ZIP](srs-vcsi-v0.2.2-public-distribution.zip?raw=true) · [frozen-document checksums](manifests/SHA256SUMS-v0.2.2.txt) |
| Development history | [Changelog](CHANGELOG.md) |

The frozen ZIPs predate the CLI and do not contain it. The current source ZIP includes the implementation and evolving documentation. Both frozen ZIPs, all seven frozen documents and their integrity records are preserved unchanged; historical case grades and expected answers are excluded from the offline reviewer packet.

## Verify locally

From `implementation/`:

```sh
python3 -W error -m unittest discover -s tests -v
```

The current suite passes **72 tests** on Python **3.12.14**. It checks calculation, validation, gate behavior and output preservation using synthetic fixtures. These tests establish software behavior within their scope, not empirical validity of the methodology or readiness of an assessed product. See the [changelog](CHANGELOG.md) for the verified development checkpoint.
