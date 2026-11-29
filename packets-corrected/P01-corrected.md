## Packet preparation notes (regression v0.2.2)

- All cited blobs verified against pinned SHAs in original package.
- a974ea0 is a restore commit that establishes the restoration event only. Original engineering-artifact chronology remains UNKNOWN unless independently established.
- STATUS.md cites a different baseline and test blob than the archived logs; linkage is DECLARED only.
- CLI handler (scanplan/__main__.py) is outside frozen evidence; UNINSPECTED.
- Reviewers must use the complete methodology bundle in methodology-v0.2.2/ and log all access deviations.
- Do not infer PRE from the restore commit.

## Original packet content follows

# P01 — PRACTICE calibration packet

Pinned candidate: [`holeyfield33-art/ScanPlan@71ce9705c00085040ba42bc82ba0e951a703f9f8`](https://github.com/holeyfield33-art/ScanPlan/tree/71ce9705c00085040ba42bc82ba0e951a703f9f8)

Rubric SHA-256: 4c9463b76af375e02a9cce94a0f836dabb57edc85a77d46f415813fcf12420f5

Scope: Malformed Unicode in the offline CLI intake repair: four free-text fields and CLI refusal, plus valid Unicode preservation. Excludes other threat kinds and actual vulnerability testing.

Budget: 45 minutes; static read-only, no new execution. Only the four listed cases are in scope. This is not a full repository audit.

## Obligations (assessment criteria; not observed results)

R1: Reject unpaired surrogate input in the four free-text fields with IntakeError. CLI must exit 1 without writing an output or displaying a traceback. R2: Valid Unicode remains deterministic and preserves authority/HOLD. Material: malformed input crashes or writes output, or valid Unicode is rejected/changed. No registered critical B3 impact for this local fixture-only slice.

## Cases

| Case | Indicator | Distinct claim to assess |
|---|---|---|
| P01-01 | V2.2 | Actual input validation in the four declared fields; distinguish code inspection from runtime evidence. |
| P01-02 | V3.3 | Sensitivity of retained Unicode regression controls to pre-fix behavior; candidate linkage matters. |
| P01-03 | E3.2 | Observable consideration of the malformed Unicode edge class before the relevant repair. |
| P01-04 | E4.3 | Whether a concrete negative oracle was established before the repair, not before project inception. |

## Frozen evidence references

- [scanplan/core.py L75–111](https://github.com/holeyfield33-art/ScanPlan/blob/71ce9705c00085040ba42bc82ba0e951a703f9f8/scanplan/core.py#L75-L111) — blob `b4392ca21bed68de95ce83520729fe9232e57a91`. String validation and field wiring.
- [tests/test_unicode_boundary.py L17–54](https://github.com/holeyfield33-art/ScanPlan/blob/71ce9705c00085040ba42bc82ba0e951a703f9f8/tests/test_unicode_boundary.py#L17-L54) — blob `72ee69bf180f2a52b20382d5ab0b5dab333dcd37`. Negative and positive assertions.
- [docs/evidence/STUDIO-ORIGIN-20261101/tests/pre_fix_tests.log L19–27](https://github.com/holeyfield33-art/ScanPlan/blob/71ce9705c00085040ba42bc82ba0e951a703f9f8/docs/evidence/STUDIO-ORIGIN-20261101/tests/pre_fix_tests.log#L19-L27) — blob `5b5307d1ece0a5ede7eda01cb20345a7b975bfce`. Historical red run.
- [docs/evidence/STUDIO-ORIGIN-20261101/tests/post_fix_tests.log L19–28](https://github.com/holeyfield33-art/ScanPlan/blob/71ce9705c00085040ba42bc82ba0e951a703f9f8/docs/evidence/STUDIO-ORIGIN-20261101/tests/post_fix_tests.log#L19-L28) — blob `0aba24ce1d3d1b44cb07f6783f3be3fdc62f9077`. Historical green run.
- [docs/evidence/STUDIO-ORIGIN-20261101/records/SPEC-original.md L20–24](https://github.com/holeyfield33-art/ScanPlan/blob/71ce9705c00085040ba42bc82ba0e951a703f9f8/docs/evidence/STUDIO-ORIGIN-20261101/records/SPEC-original.md#L20-L24) — blob `2ed2c7984f7e67b53b962643745fa10d75c87848`. Original requirement/oracle record.
- [docs/STATUS.md L4–19](https://github.com/holeyfield33-art/ScanPlan/blob/71ce9705c00085040ba42bc82ba0e951a703f9f8/docs/STATUS.md#L4-L19) — blob `a4e299c3c5a7b914d27ab8b56637893e63655cd5`. Declared candidate evidence and limits.


## Selected evidence excerpts

`core.py` selected lines 75–77:
```python
def _safe_string(value: Any, field: str, limit: int = 240) -> str:
    if not isinstance(value, str) or not value.strip() or len(value) > limit or any(ord(ch) < 32 or 0xD800 <= ord(ch) <= 0xDFFF for ch in value):
        raise IntakeError(f"{field} must be a nonempty short printable string")
```
`tests/test_unicode_boundary.py` selected lines 39–42 (assertions; use linked full range for setup):
```python
            self.assertEqual(p.returncode, 1, p.stderr)
            self.assertFalse(output.exists())
            self.assertIn('scanplan:', p.stderr)
            self.assertNotIn('Traceback', p.stderr)
```
Historical post-fix log lines 26–28: `Ran 23 tests in 4.440s` and `OK`. Inspect linked red and green records; no runtime re-execution was done in preparation.

## Observation and chronology limitations

Git path history: both core.py and test_unicode_boundary.py first appear in standalone restoration commit [a974ea0](https://github.com/holeyfield33-art/ScanPlan/commit/a974ea0e453ab571176d6638bf89e4d03bc2fe78) (author date Nov 1 19:30:25Z). The archived red/green logs are repository records, not new execution; verify ordering and linkage where possible. Original host trace not captured in packet.

## Scoped gate register

G-S1: mandatory negative CLI and four-field tests on exact candidate in local fixture environment; oracle R1. G-S2: mandatory positive deterministic Unicode check; oracle R2. H2 if mandatory candidate evidence unavailable. B3 N/A for declared critical impact (none); no live access, B4 falsification clause remains relevant.

Decision owner: human owner; calibration recommendation only. H1–H5 apply when their predicates are supported for this target. No actual release decision. Record a new-risk discovery separately.
Packet notes: a974ea0 establishes restoration event only; original engineering-artifact chronology remains UNKNOWN unless independently established.
