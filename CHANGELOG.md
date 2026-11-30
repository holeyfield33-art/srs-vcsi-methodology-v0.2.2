# VCSI development changelog

Tool versions and frozen methodology versions are separate. These entries describe repository development and publication; they do not assert a package-registry release or independent methodology qualification.

## 2026-11-29 — user documentation refresh

- Replaced the archive-only front page with CLI setup, a runnable incomplete-evidence example, report interpretation and links to the full input reference.
- Distinguished tool v0.1.0, frozen rules v0.2.2, the current source download and the two immutable distributions.
- Updated tool/reviewer navigation and documented current verification: **72/72 local tests PASS**, Python **3.12.14**, with warnings treated as errors. Runtime source, synthetic outputs and frozen publication bytes are unchanged.

## 2026-11-29 — tool v0.1.0

- Added the offline, Python-standard-library `template` and `report` commands, strict assessment validation, exact bound/coverage arithmetic and JSON/Markdown reports.
- Kept VCSI, EPI, EPI-pre and readiness gates separate; retained incomplete evidence, conservative holds and candidate/environment binding.
- Added the exact input-schema guide and a synthetic partial-assessment example after the initial 64-test implementation; the expanded suite contains **72 tests**.
- Merged in [PR #1](https://github.com/holeyfield33-art/srs-vcsi-methodology-v0.2.2/pull/1), merge commit `cc2e8a37036078c663855c0db7ef56ab3c0cdfb3`. Initial implementation: `2b934df3ab101c7cd2a8714099ebb1b6bee32742`; schema/example follow-up: `16b17a41c849c99abd5d6e59b6177b514e961326`.
- The owner waived the PR's independent review; that review was **NOT_PERFORMED**, not PASS. The merge did not qualify the methodology or resolve holds in any assessed project.

## 2026-11-29 — SRS-VCSI-005 offline reviewer publication

- Published the [offline reviewer ZIP](SRS-VCSI-005.md) at `9ff11f0c4e17b1612727762b513421105b6aab51`: seven frozen documents, 13 pinned evidence blobs, chronology/ancestry metadata, offline instructions, blank forms and an integrity verifier.
- Retained the original eight cases and rules; excluded historical case grades and answer keys. Recorded the preserved P02 citation overrun without changing frozen bytes.
- ZIP SHA-256: `e6ea64cc20f19f8ecfae99613778735b506711780f604474e4a0ffd4fd18a86f`. [Publication verification](verification/SRS-VCSI-005-verification.json) records the deterministic rebuild, offline verification and five tamper-rejection checks.

## 2026-11-29 — frozen methodology v0.2.2 distribution

- Published the verified methodology, corrected packets and original distribution ZIP at `8697e55f60c1689b3c8da6657eab6f7336c9ea95`.
- Preserve the five methodology documents, two corrected packets, original manifests and both published ZIPs. Subsequent tool and documentation work does not revise the frozen methodology.
