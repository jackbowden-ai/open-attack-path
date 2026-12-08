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

## Q-022: What are the exposure inference rules and the app-type → positions table?
- Area: Attacker model
- Type: question
- Blocks: Working out which starting positions are available (pipeline stage 4, D-032 to D-037, D-060), and so the D-033 sort.
- Notes: Replaces the drafting part of Q-010, closed by D-073. Draft from the juice-shop report (`Research/trivy/reports/juice-shop.json`, Trivy 0.77.0) with `/trivy-inspect`: which runtime dependencies imply remote, logged-in or local positions (D-034 to D-036), which misconfiguration checks count as exposure evidence (D-060), and which positions each app type implies (D-037). Juice-shop is one Node.js web app, so rules for other ecosystems and app types (CLI, library, worker) need other evidence or stay generic.
  - Trivy's integration-test golden files (`integration/testdata/*.json.golden` on `main`) are SchemaVersion 2 and cover other formats (Spring4Shell, jackson-databind, Dockerfile, Helm/Kubernetes, Terraform/AWS, 2 secrets). They come from a test fixture database, so they show the format but not a realistic project.
  - When installing Trivy: a supply-chain compromise in March 2026 (CVE-2026-33634 / GHSA-69fq-xp46-6x23) published a malicious v0.69.4 release and malicious v0.69.5/v0.69.6 Docker Hub images. Install a current release from the official GitHub releases page and verify its sigstore signature.

## Q-011: What are the numeric values in scoring?
- Area: Chain model
- Type: question
- Blocks: Link confidence (D-022) and chain scores (D-026, D-027).
- Notes: Still to set: CWE weights for specificity, source and MITRE guidance; the KEV minimum likelihood; fixed likelihoods per misconfiguration/secret category; impact value per goal and capability, respecting the orders in D-041 and D-042; the likelihood reduction for steps needing victim interaction (D-040), and whether the KEV floor applies before or after it. No longer waits on Q-010 (closed by D-073, juice-shop is the reference); set and check against test targets with known chains (testing area). D-069 also uses a threshold that may change then.

## Q-016: Does Trivy report malicious-package advisories for repo scans?
- Area: Inputs and detection
- Type: assumption
- Blocks: Runtime and build-time chains that start from the upstream-package position (D-044).
- Notes: Unconfirmed assumption behind D-044: that a Trivy filesystem scan flags known-malicious packages (e.g. OSV "MAL-" advisories), so an upstream start can be tied to a real finding as D-017 requires. If it doesn't, the upstream position can only be satisfied by the override (D-037) and needs another trigger. Check with `/vuln-data` and against a real report (Q-010).
  - 2026-12-08: the juice-shop report (Trivy 0.77.0) has no `MAL-` IDs; its 189 vulnerabilities come from two data sources only, `ghsa` (180) and `nodejs-security-wg` (9). Inconclusive, since juice-shop probably contains no malicious packages. Still to check: whether Trivy's vulnerability database includes OSV malicious-package advisories at all.
  - 2026-12-08: source check. trivy-db's language-package sources (`pkg/vulnsrc/vulnsrc.go`: bundler, composer, node, ghsa, glad, govulndb, julia, aqua) and Trivy's docs table (GitHub Advisory Database per ecosystem, Node.js Security WG, Go vulndb, OSV for crates.io only) never mention malicious packages, malware or `MAL-` IDs. vuln-list-update collects an `osvdev` feed, but trivy-db registers no osvdev source. Unconfirmed: whether GitHub's malware-type advisories reach Trivy through the GHSA feed. The evidence leans towards "not reported".
  - 2026-12-08: decided how to test it: a labelled throwaway spike in `Research/`, a minimal project whose lockfile names a package with a published GitHub malware advisory, scanned with Trivy 0.77.0 (Trivy only reads the lockfile; nothing is installed or run). D-067 makes the upstream position depend on such a finding; if Trivy doesn't report them, revisit D-044 and D-067.


## Q-023: What format and layout does the report use?
- Area: Report
- Type: question
- Blocks: Pipeline stage 8 (writing the report) and the report box in diagrams 01 and 02.
- Notes: Not yet discussed in an interview. Already required: one ranked list with runtime and build-time chains tagged (D-068), secrets redacted (D-013), data gaps, NVD mode and missing CWE data stated (D-011, D-024, D-066), Trivy version and warnings shown (D-062, D-064), the start position and its source shown (D-033, D-036), and readable by technical and non-specialist readers (D-015). Still to ask: file format (Markdown, HTML, JSON, SARIF), what each chain shows, remediation and the cheapest link to break.

## Q-024: Can a broad CWE make a finding "code execution" on its own?
- Area: Chain model
- Type: question
- Blocks: The code-execution rule in D-051, and so which chains end in the top goal.
- Notes: Found while writing the decision walkthrough (2026-12-08). express-jwt CVE-2020-15084 (juice-shop) is an authorization bypass with CWE-285 and CWE-863. Both are broad, Class-level CWEs whose catalogue entries list "Execute Unauthorized Code or Commands", and NVD's CVSS gives integrity High, so D-051 turns the bypass into code execution by itself. D-022's weights lower link confidence but drop nothing. Options to discuss: allow code execution only from Base or Variant CWEs, or only from the highest-weighted CWE, or keep it and rely on confidence.

## Q-025: When Trivy gives several CVSS vectors for one vulnerability, which one is used?
- Area: Chain model / Inputs and detection
- Type: question
- Blocks: "Requires" (D-020, D-039, D-056), the victim-interaction reduction (D-040), and so which chains are found and how they score.
- Notes: Found while writing the decision walkthrough (2026-12-08). Trivy's `CVSS` field holds one vector per source. In juice-shop, 179 vulnerabilities have a GHSA vector, 121 Red Hat and 43 NVD. They can disagree: for express-jwt CVE-2020-15084, NVD says `AV:N/AC:L/PR:N/UI:N` (no account, no victim) while GitHub says `AV:N/AC:H/PR:L/UI:R/S:C` (logged-in user, victim must act). D-022 weights CWE sources, but no decision picks a CVSS source.
