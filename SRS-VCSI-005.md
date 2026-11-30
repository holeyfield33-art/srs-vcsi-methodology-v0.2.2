# SRS-VCSI-005 — Offline reviewer ZIP

[Repository overview and current CLI](README.md) · [Tool guide](implementation/README.md) · [Development changelog](CHANGELOG.md)

[Download the offline reviewer ZIP](srs-vcsi-005-offline-reviewer.zip?raw=true)

Frozen methodology version: **v0.2.2**. Source publication commit: `8697e55f60c1689b3c8da6657eab6f7336c9ea95`.

The ZIP includes all seven frozen documents (five methodology documents and two corrected practice packets), all 13 exact pinned evidence blobs, chronology and ancestry metadata, offline navigation, reviewer instructions, blank forms, an integrity manifest and a Python standard-library verifier. Start with `START-HERE.md` after extraction. The original eight cases and grading rules are unchanged.

This is the preserved **reviewer packet**, published before the scoring CLI. To run tool v0.1.0, use the current repository source and [implementation instructions](implementation/README.md). Neither published frozen ZIP includes the CLI. The seven frozen documents remain authoritative for reviewing the original cases.

Verification: 7/7 frozen documents and 13/13 evidence blob identities matched; all 35 archive entries checked; standalone offline verification, full deterministic rebuild and five tamper-rejection checks passed. Reviewer grade fields are blank. Prior reviewer grades and case answer keys are excluded. Generic rubric anchors and preflight exercises remain unchanged in the frozen documents.

One preserved citation diagnostic: P02 cites resource.ts L1–26, while the exact blob contains 25 lines. The complete blob is included, and the offline index records the existing overrun. No frozen bytes were altered.

- [ZIP SHA-256](manifests/SHA256SUMS-SRS-VCSI-005.txt)
- [Verification results](verification/SRS-VCSI-005-verification.json)
- [Preserved v0.2.2 distribution](srs-vcsi-v0.2.2-public-distribution.zip?raw=true)

Package verification does not execute the evidence code, assign case grades, qualify the methodology or authorize a software release. The original v0.2.2 documents, packets, manifest and distribution ZIP remain unchanged.
