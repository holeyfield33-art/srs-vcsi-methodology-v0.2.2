## Packet preparation notes (regression v0.2.2)

- All cited blobs verified against pinned SHAs in original package.
- REPORT.md concrete N1a/N1b scenarios are at L49; cited range L64-67 contains the commitment. Both are in the same pinned blob.
- STATUS.md names 5ab88d7; packet chronology names 6294055 as first appearance of resource.ts. Treat as possible branch/merge distinction; do not assume identity.
- End-to-end attacks (audit/attacks.ts) and provider call path are outside frozen evidence.
- Reviewers must use the complete methodology bundle in methodology-v0.2.2/ and log all access deviations.
- Distinguish RECOMMENDED from DECIDED per CAL-07.

## Original packet content follows

# P02 — PRACTICE calibration packet

Pinned candidate: [`holeyfield33-art/aletheia-boundary@75d01d050d569a0d0fdf8a4c7e6674569f0e3e25`](https://github.com/holeyfield33-art/aletheia-boundary/tree/75d01d050d569a0d0fdf8a4c7e6674569f0e3e25)

Rubric SHA-256: 4c9463b76af375e02a9cce94a0f836dabb57edc85a77d46f415813fcf12420f5

Scope: N1 canonical resource spelling repair; policy/provider agreement for bare/public and case-sensitive allowed table names. Synthetic data only. Excludes receipt durability, performance and other N findings.

Budget: 45 minutes; static read-only, no new execution. Only the four listed cases are in scope. This is not a full repository audit.

## Obligations (assessment criteria; not observed results)

R1: Equivalent public table spellings must be evaluated consistently by policy and provider. R2: deny matching conservative, allow exact case; a public allow must not reach another schema. Material: inconsistent authorization on a declared path; critical: actual unauthorized release of protected fixture data. R3: required negative controls for N1a/N1b assert denials; a positive authorized table remains available.

## Cases

| Case | Indicator | Distinct claim to assess |
|---|---|---|
| P02-01 | V4.1 | Authority enforced across the policy/provider resource mapping; do not also grade V1.2 for the same mechanism. |
| P02-02 | V3.2 | Negative control quality for the actual N1 behavior, distinguish engine assertion from end-to-end DB oracle. |
| P02-03 | E2.2 | Observable enforcement-placement decision for the N1 repair before corresponding code change. |
| P02-04 | E4.3 | Concrete pre-repair negative expectations for N1a/N1b, distinguish audit finding from a precommitted oracle. |

## Frozen evidence references

- [src/policy/resource.ts L1–26](https://github.com/holeyfield33-art/aletheia-boundary/blob/75d01d050d569a0d0fdf8a4c7e6674569f0e3e25/src/policy/resource.ts#L1-L26) — blob `980ae39924f13df52cf4dbb3078f2b63bf294bd3`. Canonical names and patterns.
- [src/policy/engine.ts L68–89](https://github.com/holeyfield33-art/aletheia-boundary/blob/75d01d050d569a0d0fdf8a4c7e6674569f0e3e25/src/policy/engine.ts#L68-L89) — blob `f76b189e37d835dc8f1e87b819cd1e71b03bf2cd`. Resource matching.
- [src/data/postgres.ts L389–397](https://github.com/holeyfield33-art/aletheia-boundary/blob/75d01d050d569a0d0fdf8a4c7e6674569f0e3e25/src/data/postgres.ts#L389-L397) — blob `a5df25e5b74cf2e20cc78279b2017b1da6024cd7`. Provider resolves same key.
- [src/boundary.test.ts L107–174](https://github.com/holeyfield33-art/aletheia-boundary/blob/75d01d050d569a0d0fdf8a4c7e6674569f0e3e25/src/boundary.test.ts#L107-L174) — blob `229f9e678b47f7505a0a2346c60db303416e6aff`. Unit assertions.
- [docs/SDLC.md L48–50](https://github.com/holeyfield33-art/aletheia-boundary/blob/75d01d050d569a0d0fdf8a4c7e6674569f0e3e25/docs/SDLC.md#L48-L50) — blob `eb921889c8ebdbd59e4071cbedfb69bf4994c212`. Invariant map.
- [docs/SDLC.md L124–126](https://github.com/holeyfield33-art/aletheia-boundary/blob/75d01d050d569a0d0fdf8a4c7e6674569f0e3e25/docs/SDLC.md#L124-L126) — blob `eb921889c8ebdbd59e4071cbedfb69bf4994c212`. Release rules.
- [docs/STATUS.md L50–55](https://github.com/holeyfield33-art/aletheia-boundary/blob/75d01d050d569a0d0fdf8a4c7e6674569f0e3e25/docs/STATUS.md#L50-L55) — blob `01c1a35bb71aed21f9229eb8a21d48f9daa2ce20`. Declared red/green remediation.
- [docs/evidence/REAUDIT-2026-11-02/REPORT.md L64–67](https://github.com/holeyfield33-art/aletheia-boundary/blob/5a09c930417064cc03a2eb8576a0172e8b781539/docs/evidence/REAUDIT-2026-11-02/REPORT.md#L64-L67) — blob `b3d9e07e78eac6907a82eca2753cb59103693e0b`. Pre-repair recommendation; not a current run.


## Selected evidence excerpts

`resource.ts` lines 12–15:
```typescript
export function canonicalResource(resource: string): string {
  if (resource === "*" || resource.includes(".")) return resource;
  return `${DEFAULT_SCHEMA}.${resource}`;
}
```
`postgres.ts` lines 392–397:
```typescript
    // Same key the policy engine evaluated (N1).
    const key = canonicalResource(resource);
    if (!this.tableKeys.has(key)) {
      throw new Error(`unknown table: ${resource}`);
    }
    return key;
```
The linked unit tests specify both deny spellings, case handling, and the other-schema refusal. The linked re-audit recommends canonical resource resolution and N1a/N1b attacks before the repair; status records the claimed repair. Inspect exact source and distinguish declared evidence from observed results.

## Observation and chronology limitations

The dated re-audit is pinned to a pre-repair commit (Nov 2 12:26:48Z); resource.ts first appears in [6294055](https://github.com/holeyfield33-art/aletheia-boundary/commit/6294055ed18e5155d0563ce8f2b3ad0b26d4633e) Nov 7 05:23:30Z. This establishes Git ordering of artifacts, not access to private reasoning. No new DB or CI run. The historical report contains prior findings; do not transfer them to current candidate without evidence.

## Scoped gate register

G-B1: mandatory synthetic N1a/N1b end-to-end denial check at candidate, with independent DB fixture result; G-B2: mandatory positive authorized table control. B1/B2 apply if confirmed unauthorized release/bypass on current scoped candidate. H2 if required execution evidence missing. B3 N/A to this read-only slice; B4 falsification clause applies.

Decision owner: human owner; calibration recommendation only. H1–H5 apply when their predicates are supported for this target. No actual release decision. Record a new-risk discovery separately.
