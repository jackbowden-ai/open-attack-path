# Open questions

Unresolved questions and unconfirmed assumptions. When one is answered, move it to `decisions.md` and delete it here.

Entry format:

```
## Q-001: <question>
- Area: <topic>
- Type: question | assumption
- Blocks: <what can't be decided or built until this is answered>
- Notes: <options discussed, partial answers>
```

---

## Q-005: Which Trivy versions within SchemaVersion 2 are tested, and how are other reports handled?
- Area: Inputs and detection
- Type: question
- Blocks: Input parser and test fixtures.
- Notes: Schema version settled by D-046 (SchemaVersion 2 only). Still open: which Trivy versions the parser is tested against, and what happens with a legacy report or one from an untested version (refuse, or warn). Trivy's compatibility page says incompatible field changes should bump SchemaVersion but are not always flagged as breaking in release notes, so field changes can arrive without a version bump (see Q-018). Since v0.69 the report records the Trivy version that produced it. Suggested on 2026-12-08, not yet confirmed: record that version in the report and warn when it is older than the tested range.

## Q-006: How does the tool handle a report produced with the wrong Trivy flags?
- Area: Inputs and detection
- Type: question
- Blocks: Input validation, and whether the report can claim to cover misconfigurations and dev dependencies.
- Notes: Trivy's defaults conflict with D-003/D-004. Misconfig scanning is off by default and dev dependencies are excluded by default. The needed command is `trivy fs --scanners vuln,secret,misconfig --include-dev-deps --format json -o report.json <repo>`. The JSON doesn't record which flags were used, so the tool can only infer (e.g. no `config` results, no `Dev: true` packages). Options: warn, refuse, or just document the required command.
  - 2026-12-08: in Trivy v0.77.0, `--include-dev-deps` help text says it is supported for npm, yarn and gradle only; the changelog adds poetry, pnpm and Composer. For other ecosystems a missing `Dev: true` says nothing about the flag, so "no dev packages" can't reliably detect a wrong scan; D-028's "assume runtime" applies. `--list-all-pkgs` now defaults to true. `Research/trivy/` runs Trivy with the required flags.

## Q-009: Is open-attack-path static-only, or will it ever validate chains against running systems?
- Area: Scope and safety
- Type: question
- Blocks: Scope statement in the README, the confidence design, and safety rules.
- Notes: The original README describes "static vulnerability analysis", and all decisions so far reason over a Trivy report only. On 2026-11-25 the user chose to leave this out of the README mission statement until the scope and safety interview.

## Q-010: What is the capability list, and how do CWE impacts and CVSS translate into it?
- Area: Chain model
- Type: question
- Blocks: Capability matching (D-016, D-020, D-021), the curated misconfiguration/secret table, and impact values (Q-011).
- Notes: D-023 says to draft it from real data. Needs a Trivy report from one of the user's projects: `trivy fs --scanners vuln,secret,misconfig --include-dev-deps --format json -o report.json <repo>`, then `/trivy-inspect` and `/cve-lookup` on its CVEs. Trivy isn't installed on this machine yet. The same report is used to draft the exposure inference rules and the app-type → positions table (D-043, D-037).
  - 2026-12-08: the user agreed to a **provisional** draft from the demo report in `.claude/Trivy/` (Trivy's `knqyf263/vuln-image`, legacy format). Only its 17 app-dependency CVEs are usable, enriched via NVD; it has no CWE/CVSS, misconfigurations or secrets. The draft must be rechecked against a SchemaVersion 2 report from the user's own repo.
  - 2026-12-08: Trivy's integration-test golden files (`integration/testdata/*.json.golden` on `main`) are SchemaVersion 2 and add 11 more vulnerabilities with CWE and CVSS (e.g. Spring4Shell CWE-94, jackson-databind CWE-502), 10 misconfigurations (Dockerfile, Helm/Kubernetes, Terraform/AWS) and 2 secrets. They come from a test fixture database, one finding class per file, so they show the format but not a realistic project.
  - When installing Trivy: a supply-chain compromise in March 2026 (CVE-2026-33634 / GHSA-69fq-xp46-6x23) published a malicious v0.69.4 release and malicious v0.69.5/v0.69.6 Docker Hub images. Install a current release from the official GitHub releases page and verify its sigstore signature.

## Q-018: What identifier keys the curated misconfiguration table?
- Area: Chain model / Inputs and detection
- Type: question
- Blocks: The curated table (D-021).
- Notes: Found 2026-12-08 in Trivy's current golden reports: a Dockerfile check has `ID: "DS-0002"`, `Namespace: "builtin.dockerfile.DS002"` and no `AVDID` field. The vuln-data reference (and older Trivy versions) list `ID` as `DS002` with a separate `AVDID` of `AVD-DS-0002`. If the ID format changes between Trivy versions, the table needs a stable key or a normalisation rule (e.g. strip the hyphen and the `AVD-` prefix). Confirm against a report from the Trivy version actually used.

## Q-011: What are the numeric values in scoring?
- Area: Chain model
- Type: question
- Blocks: Link confidence (D-022) and chain scores (D-026, D-027).
- Notes: Still to set: CWE weights for specificity, source and MITRE guidance; the KEV minimum likelihood; fixed likelihoods per misconfiguration/secret category; impact value per goal and capability, respecting the orders in D-041 and D-042; the likelihood reduction for steps needing victim interaction (D-040), and whether the KEV floor applies before or after it. Best set after Q-010 and checked against test targets with known chains (testing area).

## Q-013: How are build-time chains presented in the report?
- Area: Report
- Type: question
- Blocks: Report layout for build-time chains (D-028).
- Notes: Their goals are settled (D-038) and they share one impact scale with runtime chains (D-042), so they can be ranked together. Still open: one combined list, or separate runtime and build-time sections. Take up in the report interview, along with how the D-033 group boundary (chains whose start isn't available) is shown.

## Q-014: How is MITRE CWE data obtained?
- Area: Inputs and detection / Operation
- Type: question
- Blocks: Capability derivation (D-020), CWE weighting (D-022) and CWE relationship evidence (D-016).
- Notes: Found while drawing the pipeline diagram. CWE consequences, relationships, abstraction level and mapping guidance all come from MITRE, but D-010 ("fetched live every run") only covers NVD, EPSS and KEV. Options include the CWE REST API per run (no key needed), or the downloadable CWE catalogue (`cwec_latest.xml.zip`) refreshed on a schedule. See the vuln-data skill.

## Q-016: Does Trivy report malicious-package advisories for repo scans?
- Area: Inputs and detection
- Type: assumption
- Blocks: Runtime and build-time chains that start from the upstream-package position (D-044).
- Notes: Unconfirmed assumption behind D-044: that a Trivy filesystem scan flags known-malicious packages (e.g. OSV "MAL-" advisories), so an upstream start can be tied to a real finding as D-017 requires. If it doesn't, the upstream position can only be satisfied by the override (D-037) and needs another trigger. Check with `/vuln-data` and against a real report (Q-010).

## Q-017: When does the upstream-package position count as available?
- Area: Attacker model
- Type: question
- Blocks: Whether chains starting from the upstream position sort with the main list or below it (D-033).
- Notes: Found while drawing the attacker model diagram. Remote, logged-in and local each have an availability rule (D-034, D-035, D-036), but upstream doesn't. Options include: always available (any project can pull a hijacked package), only when the report contains a malicious-package finding (ties to Q-016), or only through the override (D-037).
