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

(Full content from frozen archive; see local extraction for complete packet.)
