# Decisions

Settled answers from planning. Append new entries; never edit or delete old ones. If a decision changes, add a new entry that supersedes the earlier ID.

Entry format:

```
## D-001: <short title>
- Date: YYYY-MM-DD
- Area: <topic from /plan-interview checklist>
- Question: <what was asked>
- Decision: <the answer>
- Reason: <why, in the user's words where possible>
- Consequences: <what this rules in or out>
- Supersedes: <D-xxx, if any>
```

---

## D-001: Input is a single Trivy JSON report file
- Date: 2026-11-25
- Area: Inputs and detection
- Question: What does the tool read, in which format, and does it run Trivy itself?
- Decision: The input is one Trivy native JSON report (`trivy --format json`) per run, produced by the user beforehand. The tool does not run Trivy and does not merge multiple reports.
- Reason: "I want to use the output of Trivy." Native JSON chosen over CycloneDX/SPDX; "Take a file"; "Single file".
- Consequences: Vulnerability detection is delegated to Trivy; the tool does no manifest parsing or package-to-CVE matching itself. Ecosystem coverage is whatever Trivy supports. Tests can use saved Trivy reports as fixtures. The parser is tied to Trivy's JSON schema.

## D-002: Trivy is run against the repository filesystem
- Date: 2026-11-25
- Area: Targets
- Question: What is Trivy pointed at to produce the input?
- Decision: The repo filesystem (`trivy fs` / `trivy repo`), not container images.
- Reason: User's choice ("Repo filesystem").
- Consequences: No OS-package findings appear in the input. Container runtime facts (actual base image, what ships) are not visible unless expressed in IaC/Dockerfiles in the repo.

## D-003: Finding types eligible as chain links
- Date: 2026-11-25
- Area: Targets
- Question: Which kinds of Trivy findings can be links in a chain?
- Decision: Dependency vulnerabilities, misconfigurations (Dockerfile/IaC), and exposed secrets. OS-package vulnerabilities are excluded.
- Reason: User's definition of chaining covers "security flaws, misconfigurations"; secrets selected as well.
- Consequences: The chain engine must model three kinds of finding with different metadata (CVE/CWE for vulns, Trivy check IDs for misconfigs, rule IDs for secrets). Initially the user picked "Dependencies" as the only artifact type; this decision broadens that to everything Trivy reports from a repo scan except OS packages.

## D-004: Full dependency tree including dev/build dependencies
- Date: 2026-11-25
- Area: Targets
- Question: Which dependencies are included?
- Decision: Direct and transitive, runtime and dev/build dependencies.
- Reason: User's choice ("Full tree, everything").
- Consequences: Covers build-time supply-chain risk; more findings and more noise. See Q-003 on how dev dependencies interact with exposure inference.

## D-005: Definition of a vulnerability chain
- Date: 2026-11-25
- Area: Chain model
- Question: What should a "vulnerability chain" mean in the report?
- Decision: Two or more flaws or misconfigurations linked so that, in sequence, they achieve an attack none could achieve alone. Combined CVEs can amount to something more severe than any single one.
- Reason: User's words: "Vulnerability chaining is the practice of linking two or more security flaws, misconfigurations, that sequentially achieve an attack no single attack could reach on its own. This could be two separate CVEs amount to a more severe CVE."
- Consequences: Chains are capability-based (what one step gives the attacker enables the next), not dependency-tree paths. The report needs a way to express a chain's combined severity (see Q-004).

## D-006: Targets are the user's own projects
- Date: 2026-11-25
- Area: Scope and safety
- Question: Whose projects will this run against?
- Decision: The user's own projects.
- Reason: User's choice.
- Consequences: No client-scoping or authorisation workflow needed initially. Secrets handling still matters (D-013).

## D-007: Typical target is a small, single service
- Date: 2026-11-25
- Area: Targets
- Question: How large is a typical target?
- Decision: One app/repo, roughly under 50k lines.
- Reason: User's choice.
- Consequences: Exhaustive chain search is likely feasible; no need to design for multi-service system models up front.

## D-008: Application exposure is inferred from dependencies, initially
- Date: 2026-11-25
- Area: Attacker model
- Question: How does the tool know how the app is exposed (web server, CLI, privileges)?
- Decision: Infer it from the dependencies (e.g. an HTTP framework implies a network-facing server).
- Reason: User: "Infer for dependencies initially."
- Consequences: Inferred exposure must be labelled as inferred in the report. "Initially" implies a later override or profile mechanism (see Q-001).

## D-009: Enrichment engine maps CVEs to CWEs, adds EPSS, CISA KEV and NVD detail
- Date: 2026-11-25
- Area: Inputs and detection
- Question: Beyond Trivy's output, what data should the tool use to decide how flaws connect?
- Decision: Build an attack-path engine that associates CVEs with CWEs, and includes EPSS and CISA KEV data. Pull detail from NVD where it helps.
- Reason: User: "I think we will need to create an attack path engine to associate CVEs to CWEs. Add EPSS and CISA KEV in our engine too, pull any detail from NVD if we think it will help."
- Consequences: The tool needs network access. CWE becomes a key input to working out what each vulnerability gives and requires. When NVD is consulted is not yet defined (see Q-002).

## D-010: Enrichment data is fetched live on every run
- Date: 2026-11-25
- Area: Operation
- Question: How should EPSS/KEV/NVD data be obtained?
- Decision: Query live sources on every run; no local cache or offline bundle.
- Reason: User's choice ("Fetch every run").
- Consequences: Always-current data; runs need network access, are slower, and are not exactly reproducible over time.

## D-011: Fetch failures don't stop the run
- Date: 2026-11-25
- Area: Operation
- Question: What happens when EPSS, KEV or NVD can't be reached or rate-limits?
- Decision: Finish the analysis with whatever data arrived, and state in the report which sources were missing and which chains may be affected.
- Reason: User's choice ("Continue, flag gaps").
- Consequences: The report needs a data-completeness section and per-chain flags for missing enrichment.

## D-012: Optional NVD API key
- Date: 2026-11-25
- Area: Operation
- Question: Should the tool support an NVD API key?
- Decision: Use one if configured; otherwise run unauthenticated (slower).
- Reason: User's choice ("Optional key").
- Consequences: Configuration must accept a key without requiring it; the key itself must never appear in the report or logs.

## D-013: Secret values are fully redacted in the report
- Date: 2026-11-25
- Area: Scope and safety
- Question: How should exposed secrets appear in the report?
- Decision: Show only secret type, file:line and Trivy rule; never the value, even partially.
- Reason: User chose the recommended option: a chain only needs to know a secret exists and where.
- Consequences: The report is safe to share or commit. Redaction must also cover any intermediate output and logs.

## D-014: open-attack-path is a personal project
- Date: 2026-11-25
- Area: Scope and safety
- Question: Who is open-attack-path for?
- Decision: A personal project, built for the user's own use and learning. Public, but not aimed at other users yet.
- Reason: User's choice ("Personal project").
- Consequences: README is written as a personal project. No onboarding, multi-user or distribution requirements for now. Complements D-006 (it analyses the user's own projects).

## D-015: What the report should help its reader do
- Date: 2026-11-25
- Area: Report
- Question: What should the report help someone do once they've read it?
- Decision: All four: see combined risk that per-finding severity hides; prioritise fixes based on which chains are possible, not only individual CVSS scores; explain to non-specialists how an attacker could get in; learn how vulnerability chaining works in real dependency trees.
- Reason: User selected all four outcomes; they form the README mission statement.
- Consequences: The report must serve both technical readers (prioritising fixes) and non-specialists (understanding risk). This partly answers report audience, which is otherwise still to be discussed. Format and layout remain open.

## D-016: Links are decided by capability matching, with CWE relationships as evidence
- Date: 2026-11-25
- Area: Chain model
- Question: How does the engine decide that finding A can lead to finding B?
- Decision: Each finding has "requires" and "gives" capabilities. A links to B when A gives what B requires. MITRE CWE relationships (CanPrecede/CanFollow, named chains) are shown as supporting evidence for a link but don't create links on their own.
- Reason: User chose the recommended option: deterministic, explainable results (D-015) without relying on CWE links, which are too sparse to find most chains alone.
- Consequences: Every finding type needs a requires/gives mapping (D-020, D-021). Links can be explained step by step in the report. AI-judged linking is not used for this.

## D-017: Chains contain only findings from the report
- Date: 2026-11-25
- Area: Chain model
- Question: Can a chain include steps that aren't findings (e.g. "attacker logs into the cloud account")?
- Decision: No. Every step in a chain is a finding from the Trivy report.
- Reason: User's choice ("Findings only").
- Consequences: Every chain is fully evidenced. Chains that need an unreported attacker action in the middle won't be found; the next step after a secret must itself be a finding that requires credentials.

## D-018: Maximum chain length is configurable, default 3
- Date: 2026-11-25
- Area: Chain model
- Question: How long can a chain be?
- Decision: A configurable maximum, defaulting to 3 steps.
- Reason: User's choice. Targets are small single services (D-007).
- Consequences: The setting must be documented and tested. Longer runs and larger reports when users raise it.

## D-019: Only chains of two or more findings are reported
- Date: 2026-11-25
- Area: Chain model
- Question: Should a single finding that achieves a serious outcome alone appear in the report?
- Decision: No. Only chains of 2+ findings are reported; single critical findings are left to Trivy's own output.
- Reason: User's choice ("Chains only"), consistent with the chain definition (D-005).
- Consequences: The report is strictly about chaining. A single finding can still appear as a step inside chains.

## D-020: Vulnerability capabilities are derived automatically from CVSS and CWE
- Date: 2026-11-25
- Area: Chain model
- Question: Where do a dependency vulnerability's "requires" and "gives" come from?
- Decision: Derived automatically: "requires" from the CVSS vector (attack vector, privileges required, user interaction); "gives" from the CWE common consequences plus CVSS impact. No hand-curated per-CWE overrides.
- Reason: User's choice ("Auto from CVSS+CWE").
- Consequences: No per-CWE table to maintain; inherits CWE vagueness (e.g. "Varies by Context"), which the capability translation (D-023) must handle. Applies to any vulnerability with CVSS/CWE data, including non-CVE advisories such as GHSA (part of Q-007).

## D-021: Misconfiguration and secret capabilities come from a curated table with a generic fallback
- Date: 2026-11-25
- Area: Chain model
- Question: How are "requires" and "gives" defined for misconfigurations and secrets, which have no CVE or CWE (Q-007)?
- Decision: A curated table keyed by Trivy check ID and secret rule category. Where no entry exists, a generic rule for the finding's category applies, labelled lower confidence.
- Reason: User's choice ("Curated + generic fallback").
- Consequences: A curated table must be created and maintained in the repo. The same table holds these findings' fixed likelihoods (D-027). Together with D-020 and D-027 this resolves Q-007.

## D-022: All of a CVE's CWEs are kept, each weighted by how well it matches
- Date: 2026-11-25
- Area: Chain model
- Question: A CVE often has several CWEs at different levels and from different sources. Which drive capabilities (Q-008)?
- Decision: All CWEs attached to a CVE count, each with a weight for how strongly it matches the CVE. The weight comes from specificity (Variant/Base over Class/Pillar), source (e.g. NVD Primary over Secondary, vendor vs Trivy), and MITRE mapping guidance (Discouraged/Prohibited CWEs weigh little). The weight sets link confidence only: no CWE is dropped.
- Reason: User's own answer: "CWEs should be attached with weights to the strength matching the CVE." Weight factors and their use chosen in follow-up questions; agreement between sources was not chosen as a factor.
- Consequences: Resolves Q-008. Link confidence is shown in the report and kept separate from likelihood (D-026). Because nothing is dropped, broad CWEs can create many low-confidence links, so ranking carries the weight of keeping the report readable. Weight values are still to be set (Q-011).

## D-023: Capabilities use a short project-specific list, drafted from real data
- Date: 2026-11-25
- Area: Chain model
- Question: What list of attacker capabilities do "requires" and "gives" use, and how is it created?
- Decision: A short project-specific list, with a fixed translation from CWE technical impacts and CVSS. It is drafted only after looking at a real Trivy report (via /trivy-inspect and /cve-lookup).
- Reason: User's choices ("Own short list"; "From real data first").
- Consequences: Cleaner chains and plainer reports than raw CWE impacts. Blocked on a real Trivy report from one of the user's projects (Q-010).

## D-024: NVD fills gaps by default, and is fetched for every CVE when a key is set
- Date: 2026-11-25
- Area: Inputs and detection
- Question: When should the engine call NVD (Q-002)?
- Decision: By default, only when Trivy's entry lacks CWEs or a CVSS vector. When an NVD API key is configured, fetch every CVE so source weighting (D-022) has full data. Results may differ between the two modes; the report states which mode was used.
- Reason: User's choices ("Gaps, or with a key"; "Yes, state it").
- Consequences: Resolves Q-002. Refines D-009 ("NVD where it helps"). Runs are fast by default and fuller with a key.

## D-025: A reported chain must end in an attacker goal
- Date: 2026-11-25
- Area: Chain model
- Question: What makes a linked sequence of findings worth reporting?
- Decision: The last step must give a capability that counts as an attacker goal. Which goals count is decided in the attacker model.
- Reason: User's choice ("Must end in a goal"). The stricter option requiring a plausible starting position was not chosen.
- Consequences: Chains that lead nowhere serious are dropped. Depends on the attacker model's list of goals (Q-012).

## D-026: Chains are scored by likelihood × impact
- Date: 2026-11-25
- Area: Chain model
- Question: How is a whole chain scored for ranking (Q-004)?
- Decision: Score = likelihood × impact. Likelihood is the product of the steps' likelihoods (every step must succeed). Impact comes from the final capability gained. Link confidence (D-022) is shown separately and is not part of the score.
- Reason: User chose the recommended option: it separates "how likely" from "how bad" for prioritising fixes and explaining risk (D-015). Multiplying chosen over weakest-link or average.
- Consequences: Resolves Q-004. Longer chains score lower even when each step is easy. Impact values per capability are still to be set (Q-011).

## D-027: Where step likelihoods come from
- Date: 2026-11-25
- Area: Chain model
- Question: What likelihood does each step get, including findings with no EPSS score?
- Decision: CVE steps use their EPSS score. CVEs on the CISA KEV list are raised to a high minimum likelihood, whatever EPSS says. Misconfigurations, secrets and non-CVE advisories get a fixed likelihood per category, kept in the curated table (D-021).
- Reason: User's choices ("Raise to a floor"; "Fixed by category").
- Consequences: Completes the answer to Q-007. The KEV floor and category values are judgement calls still to be set (Q-011).

## D-028: Runtime and build-time chains are separate
- Date: 2026-11-25
- Area: Chain model
- Question: How do dev and build dependencies affect chains (Q-003)?
- Decision: Runtime chains never include dev dependencies. Dev dependencies form their own build-time (supply-chain) chains. Where Trivy can't tell dev from runtime (pip requirements.txt, Pipenv), packages are assumed to be runtime.
- Reason: User's choices ("Separate build chains"; "Assume runtime").
- Consequences: Resolves the chain part of Q-003; its effect on exposure inference remains open (Q-003, narrowed). Unknown packages err towards reporting a runtime chain that may not exist in production. What goals build-time chains end in is open (Q-013).

## D-029: No repeated findings, and reordered duplicates are collapsed
- Date: 2026-11-25
- Area: Chain model
- Question: How are repeated and near-duplicate chains handled?
- Decision: A finding appears at most once per chain. Chains using the same set of findings in a different order are collapsed to the highest-scoring order.
- Reason: User's choice ("No repeats, collapse sets").
- Consequences: No cycles. The report shows each set of findings once.

## D-030: Runtime attacker goals
- Date: 2026-11-26
- Area: Attacker model
- Question: Which outcomes count as attacker goals, so that a chain ending in one is reported (D-025)?
- Decision: Code execution; reading sensitive data; changing data or code; taking the service down (denial of service); privilege escalation; credential theft. The last two are set by D-031.
- Reason: User selected all four outcome options, and chose "Both are goals" for privilege escalation and credential theft.
- Consequences: Resolves the goals part of Q-012. A broad goal list means more chains are reported, including short ones and denial-of-service chains; ranking by impact order (D-041) keeps the serious ones at the top.

## D-031: Privilege escalation and credential theft are goals, not only stepping stones
- Date: 2026-11-26
- Area: Attacker model
- Question: Can a chain end at privilege escalation or credential theft, or must it continue to a final outcome?
- Decision: Both count as goals, so chains may end there. They can still appear mid-chain when a later step requires them.
- Reason: User's choice ("Both are goals").
- Consequences: Chains such as "misconfiguration → leaked API key" are reported even though findings-only chains (D-017) usually can't continue past a credential. They rank below code execution and data access (D-041).

## D-032: Four attacker starting positions
- Date: 2026-11-26
- Area: Attacker model
- Question: Which starting positions does the engine model?
- Decision: Remote with no account; logged-in user; local on the host; upstream package (a malicious or hijacked dependency or registry).
- Reason: User selected all four.
- Consequences: Resolves the starting-position part of Q-012. Starting positions are capabilities the attacker holds before the first step; a chain's first step must require only capabilities a starting position provides. Insider and physical-access positions are not modelled (physical: D-039).

## D-033: Chains whose start isn't available are reported, sorted below all others
- Date: 2026-11-26
- Area: Attacker model
- Question: What happens when a chain's first step needs a starting position that the inferred or overridden exposure doesn't provide?
- Decision: The chain is still reported, but every such chain is sorted after every chain with an available start, then by score within each group. The report states the position the chain needs.
- Reason: User's choices ("Report, ranked lower"; then "Always below" over a likelihood penalty or a separate section).
- Consequences: Keeps D-025 (no plausible start required to report a chain). Adds a sort rule on top of the D-026 score without changing the score itself. A severe chain with an unavailable start can sit below many minor ones, so the report layout should make the group boundary visible.

## D-034: "Local on the host" is available only when inferred or overridden
- Date: 2026-11-26
- Area: Attacker model
- Question: When does the local position count as available?
- Decision: Only when the exposure rules infer a local or multi-user context from runtime dependencies (e.g. a CLI tool), or the override (D-037) sets it. Otherwise local access can only be gained through a chain step.
- Reason: User's choice ("Inferred").
- Consequences: CVSS local-vector CVEs appear mid-chain, or as first steps with an unavailable start (D-033), unless local context is inferred. Needs inference rules (D-043).

## D-035: "Logged-in user" is available whenever remote access is
- Date: 2026-11-26
- Area: Attacker model
- Question: What signals that the app has user accounts an attacker could hold?
- Decision: If the remote position is available, the logged-in position is too.
- Reason: User's choice ("With remote access").
- Consequences: No auth-library detection needed. May overstate for network-facing apps with no accounts; the override (D-037) can turn it off.

## D-036: Exposure is inferred from runtime dependencies only, with an optional override
- Date: 2026-11-26
- Area: Attacker model
- Question: How is exposure worked out beyond "infer from dependencies" (Q-001, Q-003)?
- Decision: Infer exposure only from runtime dependencies (dev dependencies are ignored for inference, matching D-028), and let the user correct it with an optional exposure setting in config. Packages Trivy can't classify count as runtime (D-028).
- Reason: User chose the recommended option ("Runtime deps + override"): wrong inferences are cheap to correct on the user's own projects.
- Consequences: Resolves Q-001 and Q-003. The report must say whether each position came from inference or from the override.
- Supersedes: D-008 (in part: exposure is no longer inference-only, and dev dependencies are excluded from inference)

## D-037: The exposure override sets an app type and per-position adjustments
- Date: 2026-11-26
- Area: Attacker model
- Question: What can the exposure override set?
- Decision: An app type (e.g. web service, CLI, library, background worker) that implies a set of positions, plus optional on/off adjustments to individual positions on top of it.
- Reason: User's choice ("Both").
- Consequences: Needs an app-type → positions table, documented alongside the inference rules. Per-position settings take precedence over the app type, and both take precedence over inference.

## D-038: Build-time chain goals
- Date: 2026-11-26
- Area: Attacker model
- Question: Which goals do build-time (supply-chain) chains end in (Q-013)?
- Decision: Code execution on a developer or CI machine; stealing build-time secrets (CI secrets, registry tokens, deploy keys); tampering with the built artifact or published package. The runtime goals (D-030, D-031) also count when applied to the build environment.
- Reason: User selected all four options, including "Same as runtime".
- Consequences: Resolves the goals part of Q-013. How build-time chains are presented stays open (Q-013, narrowed). Order in D-042.

## D-039: How CVSS attack vector maps onto starting positions
- Date: 2026-11-26
- Area: Attacker model
- Question: How are the CVSS attack-vector values used?
- Decision: Network → remote. Adjacent network → remote (a small overstatement). Local → local on the host. Physical → excluded: CVEs that need physical access are never chain steps.
- Reason: User's choice ("Adjacent=remote, Physical=out").
- Consequences: The position list stays at four (D-032). Physical-access CVEs never appear in the report.

## D-040: Steps needing victim interaction are allowed, with reduced likelihood
- Date: 2026-11-26
- Area: Attacker model
- Question: How are steps whose CVSS says "user interaction: required" treated?
- Decision: They can appear anywhere in a chain; their likelihood is multiplied by a reduction factor.
- Reason: User's choice ("Allowed, lower likelihood").
- Consequences: Refines D-027: such a step's likelihood is its D-027 likelihood times this factor. The factor's value, and whether the KEV floor applies before or after it, are added to Q-011.

## D-041: Runtime goals are ranked by a fixed impact order
- Date: 2026-11-26
- Area: Attacker model
- Question: How does impact differ between goals?
- Decision: Code execution > reading sensitive data ≈ changing data or code > privilege escalation ≈ credential theft > taking the service down.
- Reason: User chose the recommended order: midpoint goals (D-031) rank below final outcomes, and denial of service is last because many CVEs give only that.
- Consequences: Sets the order of impact values for D-026; the numbers stay in Q-011 and must respect this order.

## D-042: Build-time goal order
- Date: 2026-11-26
- Area: Attacker model
- Question: Where do build-time goals rank, against each other and against runtime goals?
- Decision: Tampering with the shipped artifact ranks equal to code execution (it reaches production and users) > code execution on a developer or CI machine > stealing build secrets. The runtime order (D-041) applies to the rest.
- Reason: User's choice ("Tamper output on top").
- Consequences: Build-time and runtime chains share one impact scale, so their scores can be compared. Numbers stay in Q-011.

## D-043: Exposure inference rules are drafted from real data
- Date: 2026-11-26
- Area: Attacker model
- Question: Where do the dependency → position rules come from?
- Decision: Drafted together with the capability list (Q-010, D-023) from a real Trivy report of one of the user's projects, then extended.
- Reason: User chose the recommended option ("From real data"): the same approach as the capability list.
- Consequences: Exposure inference, and the app-type table (D-037), are blocked on Q-010 (a real Trivy report).

## D-044: The upstream position can start both build-time and runtime chains
- Date: 2026-11-26
- Area: Attacker model
- Question: Does the upstream-package position start only build-time chains?
- Decision: It can start either kind: a malicious runtime dependency can start a runtime chain.
- Reason: User's choice ("Both").
- Consequences: Runtime chains starting from upstream depend on Trivy reporting malicious-package advisories, which is unconfirmed (Q-016).

## D-045: Misconfigurations and secrets can be steps in both runtime and build-time chains
- Date: 2026-11-26
- Area: Chain model
- Question: How are misconfigurations and secrets assigned to runtime or build-time chains (Q-015)?
- Decision: Every misconfiguration and secret can appear in either kind of chain. No file-location rules and no extra column in the curated table.
- Reason: User's choice ("Both chain types").
- Consequences: Resolves Q-015. The simplest option, but it may produce build-time chains through runtime-only settings (and the reverse), which the report reader has to judge.

## D-046: Only Trivy SchemaVersion 2 reports are accepted
- Date: 2026-12-08
- Area: Inputs and detection
- Question: Which Trivy JSON formats does the tool accept (Q-005)?
- Decision: Only reports with `"SchemaVersion": 2`, the format Trivy has written since v0.20.0 and still writes today. The legacy format (a top-level list of results, Trivy v0.19 and earlier) is not supported.
- Reason: User: "I believe we should support only schemaVersion 2." No current Trivy can produce the legacy format, and it lacks fields the engine relies on (`CweIDs`, `CVSS`, `Class`, `Packages`, `Dev`).
- Consequences: Narrows Q-005: still open are which Trivy versions within SchemaVersion 2 are tested, and what the tool does with a legacy or untested report (ties to input validation, Q-006). The legacy demo report in `.claude/Trivy/` can still be used for planning (its CVE IDs, looked up via NVD), but not as an input fixture.

## D-047: The misconfiguration table is keyed by check ID in its current form
- Date: 2026-12-08
- Area: Chain model / Inputs and detection
- Question: What identifier keys the curated misconfiguration table (Q-018)?
- Decision: The check `ID` in the form current Trivy writes it (`DS-0001`, `AWS-0124`). Older forms are normalised to it: `DS002` → `DS-0002`, `AVD-DS-0002` → `DS-0002`.
- Reason: User chose the recommended option. Seen in the juice-shop report (Trivy 0.77.0): `ID: "DS-0001"`, `Namespace: "builtin.dockerfile.DS001"`, no `AVDID` field. The current form matches Trivy's documentation URLs (`avd.aquasec.com/misconfig/aws-0017`), so table entries are easy to look up.
- Consequences: Resolves Q-018. One normalisation rule to maintain. A check whose ID matches no entry, in any form, gets the generic fallback (D-049).

## D-048: The secret table is keyed by secret Category
- Date: 2026-12-08
- Area: Chain model
- Question: Trivy gives secrets both a `RuleID` (e.g. `private-key`) and a `Category` (e.g. `AsymmetricPrivateKey`). Which keys the curated table (D-021)?
- Decision: `Category`.
- Reason: User chose the recommended option: it matches D-021's wording, and what matters for a secret is what the credential unlocks, which the category says.
- Consequences: Fewer table entries than one per rule. Each category maps to a credential type (D-057).

## D-049: The misconfiguration fallback is chosen by provider and service
- Date: 2026-12-08
- Area: Chain model
- Question: When a misconfiguration has no curated entry, D-021 applies a generic rule "for the finding's category". What is the category?
- Decision: The provider and service (e.g. `aws/ec2`, `aws/elb`, `dockerfile`), taken from the finding's `CauseMetadata` or `Namespace`.
- Reason: User chose the recommended option: narrow enough to say something useful (a network rule versus encryption at rest) without one entry per check.
- Consequences: The curated table also holds one generic rule per provider and service. Checks from an unknown provider or service still need a last-resort rule.

## D-050: Provisional capability list
- Date: 2026-12-08
- Area: Chain model
- Question: What capabilities do "requires" and "gives" use (Q-010, D-023)?
- Decision: A medium-sized list, drafted from the juice-shop report (Trivy 0.77.0, 148 unique vulnerabilities, 83 CWEs, 89 misconfigurations, 5 secrets):
  - Starting positions (D-032): remote with no account; logged-in user; local on the host; upstream package.
  - Stepping stones: privileged user (D-056); read files on the server; write files on the server; make server-side requests (SSRF, from CWE-918); control a victim's browser session (D-053); cloud credential; signing or private key; service password or token (D-057).
  - Runtime goals (D-030): code execution; read sensitive data; change data or code; privilege escalation; credential theft; denial of service.
  - Build-time goals (D-038): code execution on a developer or CI machine; steal build secrets; tamper with the built artifact.
  The list is **provisional** until checked against a report from one of the user's own projects.
- Reason: User chose the recommended "medium" size and to record it as provisional. Juice-shop is realistic and SchemaVersion 2, but it is not the user's project (D-006).
- Consequences: Narrows Q-010 to re-checking the list. Translation rules are in D-051 to D-055. Unblocks drafting exposure rules (D-043) and scoring values (Q-011) against the same list.

## D-051: CWE consequences count only when the CVSS impact confirms them
- Date: 2026-12-08
- Area: Chain model
- Question: D-020 derives "gives" from CWE consequences plus CVSS impact. How do they combine when they disagree?
- Decision: A CWE consequence gives its capability only if the CVSS impact backs it. Provisional mapping:
  - Execute Unauthorized Code → code execution, if integrity impact is High.
  - Read Application Data, Read Memory → read sensitive data, if confidentiality is at least Low.
  - Read Files or Directories → read files, if confidentiality is at least Low.
  - Modify Application Data, Modify Memory → change data or code, if integrity is at least Low.
  - Modify Files or Directories → write files, if integrity is at least Low.
  - Gain Privileges or Assume Identity → privilege escalation; confirming threshold still to be set (Q-019).
  - DoS (any kind) → denial of service, if availability is at least Low.
  - Bypass Protection Mechanism → see D-055.
  - Hide Activities, Reduce Performance → ignored.
  A vulnerability with no CVSS vector keeps its CWE consequences unconfirmed, at reduced link confidence.
- Reason: User chose the recommended option. In the juice-shop report, CWE-22 (path traversal, 15 vulnerabilities) lists code execution, but its CVEs are mostly high confidentiality with no integrity impact. Taking either source alone would turn every path traversal into code execution.
- Consequences: Refines D-020. Fewer false links. The threshold values are judgement calls that may change when checked against test targets (Q-011).

## D-052: Vague CWE consequences fall back to CVSS, which never gives code execution alone
- Date: 2026-12-08
- Area: Chain model
- Question: What does a finding give when its CWE consequences are only "Varies by Context", "Other", "Unexpected State" or "Alter Execution Logic"? And can the CVSS impact alone give code execution?
- Decision: Those consequences are ignored and "gives" comes from the CVSS impact alone, at lower link confidence: confidentiality → read sensitive data, integrity → change data or code, availability → denial of service. CVSS alone never gives code execution, even at High/High/High; that needs a CWE consequence saying so.
- Reason: User chose both recommended options. High on all three is common for bugs that are not code execution (11 vulnerabilities in juice-shop).
- Consequences: Findings with vague CWEs still take part in chains, but can't be the code-execution step.

## D-053: Client-side vulnerabilities give a browser-session capability, chosen by CWE
- Date: 2026-12-08
- Area: Chain model
- Question: How are vulnerabilities whose impact lands in a victim's browser (e.g. XSS) modelled?
- Decision: Vulnerabilities with a client-side CWE (XSS: CWE-79, CWE-80 and related; CSRF: CWE-352) give "control a victim's browser session" instead of server-side capabilities. This capability can satisfy steps that need a logged-in user. It never counts as code execution on the server. Whether a CWE counts as client-side is decided by a short list kept in the repo, not by the CVSS "scope changed" flag.
- Reason: User chose "separate browser capability", then "CWE family" for how it is decided. In juice-shop, node-tar CVE-2026-24842 is "scope changed" and needs a victim's action, like the XSS findings, but it is file creation.
- Consequences: XSS no longer reads as remote code execution. The client-side CWE list is still to be written (Q-020).

## D-054: CVSS v4 vectors are read as well as v3
- Date: 2026-12-08
- Area: Chain model / Inputs and detection
- Question: 28 of the 148 juice-shop vulnerabilities have only a CVSS v4 vector. How are they handled?
- Decision: Read v4 as well. AV, PR and UI map as in v3. VC/VI/VA are the impact on the app. SC/SI/SA (impact on other systems) are treated like v3 "scope changed". When both versions exist, v3 is used.
- Reason: User chose the recommended option. It covers all 28 without extra fetches.
- Consequences: Refines D-020 and D-039. A missing v3 vector alone doesn't trigger an NVD lookup when v4 is present (D-024 still applies when neither is present).

## D-055: "Bypass Protection Mechanism" means an authentication bypass only for authentication CWEs
- Date: 2026-12-08
- Area: Chain model
- Question: "Bypass Protection Mechanism" is one of the most common CWE consequences (about 30 CWEs in juice-shop). What does it give?
- Decision: Only CWEs about authentication or authorisation (e.g. CWE-287, 290, 295, 347, 285, 863) give an authentication bypass. An authentication bypass gives the logged-in user capability. For other CWEs the phrase is ignored and CVSS decides (D-052).
- Reason: User chose both recommended options. Treating every bypass as an authentication bypass would link, for example, weak hashing to logged-in access.
- Consequences: An authentication bypass doesn't give privileged user (D-056). The authentication CWE list is still to be written (Q-020).

## D-056: CVSS "privileges required: High" requires a privileged-user capability
- Date: 2026-12-08
- Area: Chain model / Attacker model
- Question: CVSS PR:High means an admin or privileged account is needed. How is it handled?
- Decision: A new "privileged user" capability. No starting position provides it, so it must be gained through a step: privilege escalation, or a stolen admin credential.
- Reason: User chose the recommended option; it matches what the CVSS score means.
- Consequences: Extends D-032's positions with a capability that is only gained mid-chain. PR:Low requires logged-in user; PR:None requires only the position from the attack vector (D-039).

## D-057: Credentials are typed by what they unlock
- Date: 2026-12-08
- Area: Chain model
- Question: Is "holds a credential" one capability, or typed?
- Decision: Typed: cloud credential, signing or private key, service password or token. Each secret category (D-048) maps to one type in the curated table.
- Reason: User chose the recommended option: a JWT signing key can feed "forge a session" steps without also feeding cloud steps.
- Consequences: The curated table needs a category → credential type mapping, and a rule for categories it doesn't list (Q-021). The credential theft goal (D-030) is met by gaining any type.

## D-058: Hardening-only misconfigurations give nothing and are left out of chains
- Date: 2026-12-08
- Area: Chain model
- Question: How are checks that give an attacker nothing directly treated (e.g. AWS-0124 missing rule description, 35 of 89 in juice-shop; DS-0026 no HEALTHCHECK; DS-0001 `:latest` tag; AWS-0178 VPC flow logs off)?
- Decision: The curated table marks them as giving no capability, so they are never chain steps. The report states how many findings were left out this way.
- Reason: User chose the recommended option.
- Consequences: The curated table needs a "gives nothing" marker. Nothing disappears silently.

## D-059: A configurable list of ignored paths, empty by default
- Date: 2026-12-08
- Area: Inputs and detection
- Question: In juice-shop, 82 of 89 misconfigurations are in challenge snippets (`data/static/codefixes/*.tf`) and 2 of 5 secrets are in test specs, which are probably never deployed. Trivy can't tell. Can paths be ignored?
- Decision: The user can list paths to ignore in config. Nothing is ignored unless listed. The report says which paths were ignored and how many findings that removed.
- Reason: User chose the recommended option: predictable, and wrong guesses are the user's to correct. Built-in test/fixture exclusions were not chosen because they could hide a real key committed in a test file.
- Consequences: Separate from D-045 (runtime versus build-time): this decides whether a finding counts at all. Applies to all three finding types.

## D-060: Misconfigurations that expose the app count as exposure evidence
- Date: 2026-12-08
- Area: Attacker model
- Question: Should misconfigurations such as AWS-0053 ("load balancer is exposed to the internet") or AWS-0164 ("public IP by default") affect exposure?
- Decision: Yes. They can make the remote position available, labelled in the report as inferred from infrastructure code. They are not chain steps for this purpose.
- Reason: User chose the recommended option. Making them chain steps would pair every public load balancer with every remote CVE as a two-step chain.
- Consequences: The curated table marks which checks are exposure evidence. Ignored paths (D-059) apply first. Precedence otherwise stays as in D-037: the override beats inference.
- Supersedes: D-036 (in part: exposure is inferred from runtime dependencies and from exposure misconfigurations, not from runtime dependencies only)

## D-061: open-attack-path is static analysis only
- Date: 2026-12-08
- Area: Scope and safety
- Question: Is open-attack-path static-only, or will it ever validate chains against running systems (Q-009)?
- Decision: Static only. The tool reasons over the Trivy report (and the enrichment data) and never contacts or tests a running system.
- Reason: User chose the recommended option: every decision so far assumes it (D-001, D-017), and it needs no safety rules for live testing.
- Consequences: Resolves Q-009. The README can describe the tool as static analysis. Confidence stays a matter of evidence and link confidence (D-022), with no "validated" level. No authorisation workflow for live targets is needed.

## D-062: Legacy reports are refused; untested Trivy versions are analysed with a warning
- Date: 2026-12-08
- Area: Inputs and detection
- Question: What does the tool do with a report it wasn't tested against (Q-005)?
- Decision: A report without `"SchemaVersion": 2` is refused with a clear message (D-046). A SchemaVersion 2 report made by a Trivy version outside the tested range (D-063), or one that doesn't record its Trivy version (before v0.69), is analysed, and the report warns that the version is untested. The Trivy version is shown in the report.
- Reason: User chose the recommended option: refusing legacy input matches D-046, and warning instead of refusing keeps newer Trivy releases usable.
- Consequences: Resolves Q-005 together with D-063. Field changes that arrive without a SchemaVersion bump surface as a warning rather than a refusal, so fixtures must be re-checked when the tested range moves.

## D-063: The tested Trivy baseline is 0.77.0, raised deliberately
- Date: 2026-12-08
- Area: Inputs and detection
- Question: Which Trivy version is the parser and its test fixtures tested against (Q-005)?
- Decision: Trivy 0.77.0. Newer versions are added to the tested range only after the fixtures are re-checked with them.
- Reason: User chose the recommended option: it is the version that produced the juice-shop report behind D-047 to D-060.
- Consequences: Resolves Q-005 with D-062. Test fixtures come from Trivy 0.77.0 (the juice-shop report is the first). Moving the baseline is a deliberate step with its own fixture check.

## D-064: Suspected wrong Trivy flags give a warning, not a refusal
- Date: 2026-12-08
- Area: Inputs and detection
- Question: How does the tool handle a report that seems to have been made without the required flags (Q-006)?
- Decision: The run continues. The report's data-completeness section (D-011) says what seems to be missing, for example no misconfiguration results ("was `--scanners misconfig` used?") or no dev packages in an ecosystem where Trivy marks them, and shows the required command: `trivy fs --scanners vuln,secret,misconfig --include-dev-deps --format json -o report.json <repo>`.
- Reason: User chose the recommended option. The JSON doesn't record the flags, and a correct report can legitimately have no IaC or no dev dependencies, so refusing would block valid input.
- Consequences: Resolves Q-006. The dev-package check only applies to ecosystems where Trivy can mark dev dependencies (npm, yarn, pnpm, gradle, Poetry, Composer). Elsewhere D-028's "assume runtime" applies and nothing is warned. The exact signals are defined when the parser is built.

## D-065: MITRE CWE data comes from the full catalogue, downloaded every run
- Date: 2026-12-08
- Area: Inputs and detection / Operation
- Question: How is MITRE CWE data (consequences, relationships, abstraction, mapping guidance) obtained (Q-014)?
- Decision: Download MITRE's catalogue (`cwec_latest.xml.zip`) once at the start of every run, alongside the live NVD, EPSS and KEV queries. No local cache.
- Reason: User chose the recommended option: one request, always current like D-010, and the whole hierarchy is available for the child-CWE rule (D-070). Source facts from the vuln-data reference (CWE REST API and bulk download, checked 2026-11-25).
- Consequences: Resolves Q-014. Every run needs to reach cwe.mitre.org. Extends D-010 to CWE data. Failures are handled by D-066.

## D-066: A failed CWE download doesn't stop the run
- Date: 2026-12-08
- Area: Operation
- Question: What happens when the CWE catalogue can't be downloaded?
- Decision: The run continues as D-011 says for other sources. "Gives" comes from the CVSS impact alone at lower link confidence (as D-052 does for vague CWEs), and the report states that CWE data was missing and that the client-side and authentication rules (D-053, D-055) couldn't be applied.
- Reason: User chose the recommended option: one MITRE outage shouldn't block every run.
- Consequences: Without CWE data no step can give code execution (D-052), and CWE relationship evidence (D-016) is missing, so the report must flag the affected chains.

## D-067: The upstream position is available only when the report contains a malicious-package finding
- Date: 2026-12-08
- Area: Attacker model
- Question: When does the upstream-package position count as available (Q-017)?
- Decision: Only when the report contains a malicious-package finding; that finding is also the one the chain starts from. The exposure override (D-037) can still switch it on or off, as for every position.
- Reason: User chose the recommended option: it ties the position to evidence, as D-017 requires.
- Consequences: Resolves Q-017. Whether Trivy reports malicious packages at all is still unconfirmed (Q-016). If it doesn't, upstream starts only come from the override, and D-044 is revisited.

## D-068: Runtime and build-time chains share one ranked list, each tagged
- Date: 2026-12-08
- Area: Report
- Question: How are build-time chains presented in the report (Q-013)?
- Decision: One ranked list containing both kinds, each chain tagged runtime or build-time.
- Reason: User chose the recommended option: they share one impact scale (D-042), and the most serious chains should come first whatever their kind (D-015).
- Consequences: Resolves Q-013. The D-033 rule still applies across the whole list (chains whose start isn't available sort below all others), so the layout must make that boundary visible. The rest of the report's format and layout is still to be discussed.

## D-069: Privilege escalation needs high integrity impact to be confirmed
- Date: 2026-12-08
- Area: Chain model
- Question: Which CVSS impact confirms the CWE consequence "Gain Privileges or Assume Identity" (Q-019)?
- Decision: Integrity impact High, the same bar as code execution in D-051.
- Reason: User chose the recommended option: taking on another identity means acting with its rights, which CVSS records as high integrity impact.
- Consequences: Resolves Q-019 and completes D-051's provisional mapping. Like the other thresholds, it may change when checked against test targets.

## D-070: Authentication and client-side CWE lists: seeds plus their descendants
- Date: 2026-12-08
- Area: Chain model
- Question: Which CWEs count as authentication-related (D-055) and which as client-side (D-053), and do child CWEs count (Q-020)?
- Decision: Each list holds seed CWEs, and every descendant of a seed in MITRE's research view (1000) counts too.
  - Authentication: CWE-287, 290, 295, 347, 285, 863, 306 (missing authentication for a critical function), 639 (authorisation bypass through a user-controlled key), 384 (session fixation).
  - Client-side: CWE-79, 80, 352, 601 (open redirect), 1021 (clickjacking), 942 (permissive cross-domain policy).
- Reason: User chose seeds plus children (recommended), then added CWE-306, 639 and 384 to the authentication list and CWE-601, 1021 and 942 to the client-side list. CWE-798 (hard-coded credentials) was offered and not added.
- Consequences: Resolves Q-020. The hierarchy comes from the CWE catalogue (D-065). Client-side CWEs give the browser-session capability (D-053), including open redirect, clickjacking and permissive CORS. The lists live in the repo next to the curated table and stay provisional until Q-010.

## D-071: Secret categories map to credential types; unknown categories give a service token at lower confidence
- Date: 2026-12-08
- Area: Chain model
- Question: Which credential type does each Trivy secret category give, and what does an unlisted category give (Q-021)?
- Decision: Initial mapping of Trivy's built-in categories:
  - Cloud credential: AWS, Google, Azure, Alibaba.
  - Signing or private key: AsymmetricPrivateKey, Age, Symfony.
  - Code or package publishing token (D-072): GitHub, GitLab, Bitbucket, Npm, PyPI, RubyGems, Clojars, Docker, Maven, Private Packagist, HashiCorp, Pulumi.
  - Service password or token: every other built-in category, including JWT.
  A category not in the table gives a service password or token, labelled lower confidence.
- Reason: User chose the recommended options. Trivy's `JWT` category matches a token, not the key that signs tokens, so it is a service token. (D-057's example of a JWT signing key would come from AsymmetricPrivateKey or Symfony.) Categories from Trivy's `pkg/fanal/secret/builtin-rules.go` on main (65 categories), read 2026-12-08.
- Consequences: Resolves Q-021. Provisional until checked against the user's own project (Q-010). Custom Trivy secret rules with new categories fall to the default.

## D-072: A fourth credential type: code or package publishing token
- Date: 2026-12-08
- Area: Chain model
- Question: How are package-registry and code-hosting tokens typed, given they can publish code?
- Decision: As a new credential type, "code or package publishing token", alongside the three in D-057. It is also a stepping-stone capability in the provisional list.
- Reason: User chose the recommended option: build-time steps towards tampering with the built artifact (D-038, D-042) can require it specifically, instead of treating an npm publish token like a chat-service token.
- Consequences: Gaining it counts as credential theft (D-030), as any credential type does. Build-time chains can now end in or pass through publishing access.
- Supersedes: D-057 (in part: four credential types, not three); D-050 (in part: adds the publishing-token stepping stone)

## D-073: The juice-shop report is the reference project; the capability model is no longer provisional
- Date: 2026-12-08
- Area: Chain model / Attacker model
- Question: Q-010 asked whether the provisional capability list holds up on one of the user's own projects. The user asked to use the juice-shop report for it; since the list was drafted from that report, a re-check against it would be circular. What does using juice-shop mean?
- Decision: The juice-shop report (`Research/trivy/reports/juice-shop.json`, Trivy 0.77.0) is the reference project in place of "one of the user's own projects". The capability list, translation rules, CWE lists and secret mapping (D-050 to D-055, D-069 to D-072) are no longer provisional. The exposure inference rules and the app-type → positions table (D-043, D-037) are drafted from the same report (Q-022).
- Reason: User: "for q-010 please use the trivy report from the juice shop", then chose "Juice-shop is the reference" over keeping the list provisional or adding a second report.
- Consequences: Resolves Q-010. The model is fitted to one deliberately vulnerable Node.js app, so ecosystems and finding types juice-shop lacks (e.g. Python or Go dependencies, other IaC providers) are untested; later changes to the model are made as new decisions, as for any other. D-006 is unchanged: the tool still targets the user's own projects. Scoring values (Q-011) no longer wait on Q-010, only on test targets.
- Supersedes: D-023 (in part: drafted from juice-shop, not the user's project); D-043 (in part: exposure rules drafted from juice-shop); D-050 (in part: no longer provisional)
