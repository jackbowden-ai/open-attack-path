# Internal pipeline

The stages inside open-attack-path, from Trivy JSON in to report out, with the data passed between them. Based on decisions up to D-073. Stage order shows data dependencies only; how the stages are built is not decided.

Boxes carry short titles. The full detail of each box, with the decisions it rests on, is in the [table below the diagram](#box-details). In the [interactive viewer](viewer.html) the same detail opens when you click a box.

```mermaid
---
config:
  flowchart:
    wrappingWidth: 260
---
flowchart TB
    in[/"Trivy JSON report"/]

    s1["1. Load and check the report"]
    s2["2. Extract findings"]
    ign[/"Paths to ignore (config)"/]
    d2a[/"Findings: 3 kinds"/]
    d2b[/"Package list, incl. dev dependencies"/]

    s3["3. Enrich findings"]
    ext[("NVD, EPSS, CISA KEV")]
    d3a[/"Enriched findings"/]
    d3b[/"Data gaps and NVD mode"/]

    s4["4. Work out available starting positions<br/>open: Q-022"]
    ovr[/"Exposure override (config)"/]
    d4[/"Available starting positions"/]

    s5["5. Assign capabilities to each finding<br/>open: Q-024, Q-025"]
    cwe[("MITRE CWE catalogue")]
    tbl[/"Curated table<br/>open: Q-011"/]
    d5[/"Findings with requires and gives"/]

    s6["6. Build chains<br/>open: Q-016"]
    d6[/"Candidate chains: runtime and build-time"/]

    s7["7. Score and rank chains<br/>open: Q-011"]
    d7[/"Ranked chains"/]

    s8["8. Write the report<br/>OPEN: format and layout, Q-023"]
    out[/"Attack-path report"/]

    in --> s1 --> s2
    ign -.-> s2
    s2 --> d2a
    s2 --> d2b
    d2a --> s3
    s3 <-->|"live queries"| ext
    s3 --> d3a
    s3 --> d3b
    d2b -->|"runtime only (D-036)"| s4
    d2a -->|"exposure misconfigurations (D-060)"| s4
    tbl -.->|"exposure-evidence marker"| s4
    ovr -.-> s4
    s4 --> d4
    d3a --> s5
    cwe --> s5
    tbl --> s5
    s5 --> d5 --> s6
    d2b -->|"dev or runtime (D-028)"| s6
    d4 -->|"is each chain's start available (D-033)"| s7
    s6 --> d6 --> s7
    tbl --> s7
    s7 --> d7 --> s8
    d4 --> s8
    d3b --> s8
    s8 --> out

    subgraph legend["Key"]
        direction LR
        k1["Decided"]
        k2["Decided, with open parts"]
        k3["Not decided yet"]
        k4[/"Data"/]
        k5[("External source")]
    end

    classDef decided fill:#e8f1fb,stroke:#2563eb,color:#111
    classDef partial fill:#e8f1fb,stroke:#d97706,stroke-width:2px,color:#111
    classDef open fill:#fff4e5,stroke:#d97706,stroke-dasharray:5 5,color:#111
    classDef data fill:#f3f4f6,stroke:#6b7280,color:#111
    classDef external fill:#ecfdf5,stroke:#059669,color:#111
    class s1,s2,s3,k1 decided
    class s4,s5,s6,s7,k2 partial
    class s8,k3 open
    class in,d2a,d2b,d3a,d3b,d4,d5,d6,d7,out,tbl,ovr,ign,k4 data
    class ext,cwe,k5 external
```

## Box details

| Box | Title | Detail |
|---|---|---|
| `in` | Trivy JSON report | One Trivy JSON report per run (D-001) |
| `s1` | 1. Load and check the report | SchemaVersion 2 only; a legacy report is refused with a clear message (D-046, D-062)<br>untested Trivy version, or none recorded: analysed, with a warning (D-062)<br>tested baseline: Trivy 0.77.0 (D-063)<br>signs of wrong flags (no misconfigurations, no dev packages where Trivy marks them): warned, with the required command (D-064) |
| `s2` | 2. Extract findings | Extract findings (D-003)<br>dependency vulnerabilities, misconfigurations, secrets<br>OS packages excluded<br>secret values never kept (D-013)<br>findings in ignored paths dropped and counted (D-059) |
| `ign` | Paths to ignore (config) | Optional list of paths to ignore in config (D-059) |
| `d2a` | Findings: 3 kinds | Dependency vulnerabilities, misconfigurations and secrets (D-003) |
| `d2b` | Package list, incl. dev dependencies | Package list, including dev dependencies (D-004) |
| `s3` | 3. Enrich findings | Enrich findings (D-009)<br>CWEs, EPSS score, KEV status, queried live every run (D-010)<br>NVD only to fill gaps, or for every CVE when an API key is set (D-024) |
| `ext` | NVD, EPSS, CISA KEV | NVD API, optional key (D-012)<br>FIRST EPSS API<br>CISA KEV feed |
| `d3a` | Enriched findings | Findings with CWEs, EPSS score and KEV status added (D-009) |
| `d3b` | Data gaps and NVD mode | Data gaps: sources that failed (D-011)<br>NVD mode used (D-024) |
| `s4` | 4. Work out available starting positions | Work out which starting positions are available (D-032)<br>remote with no account, logged-in user, local on the host, upstream package<br>inferred from runtime dependencies (D-036)<br>and from misconfigurations marked as exposure evidence, e.g. public load balancer (D-060)<br>override beats inference: app type, then per-position on/off (D-037)<br>logged-in user available whenever remote is (D-035)<br>local on the host only when inferred or overridden (D-034)<br>OPEN: inference rules and app-type table, drafted from the juice-shop report (D-043, D-073, Q-022) |
| `ovr` | Exposure override (config) | Optional exposure override in config (D-037) |
| `d4` | Available starting positions | Available starting positions, each marked inferred, from IaC, or overridden (D-036, D-060) |
| `s5` | 5. Assign capabilities to each finding | Assign capabilities to each finding, from the capability list (D-050), no longer provisional (D-073)<br>see diagram 06 for the translation rules<br>vulnerabilities: requires from CVSS v3 or v4 (D-020, D-054, D-056), gives from CWE consequences confirmed by CVSS impact (D-051 to D-055)<br>misconfigurations and secrets: curated table keyed by check ID or secret category, fallback by provider and service at lower confidence (D-021, D-047 to D-049)<br>hardening-only checks give nothing and are counted (D-058)<br>every CWE kept, weighted by specificity, source and MITRE guidance (D-022)<br>authentication and client-side CWEs: seed lists plus their descendants (D-053, D-055, D-070)<br>privilege escalation confirmed by high integrity impact (D-069)<br>secrets give one of four credential types (D-057, D-071, D-072)<br>OPEN: can a broad CWE give code execution on its own (Q-024); which CVSS source when Trivy has several (Q-025) |
| `cwe` | MITRE CWE catalogue | Consequences, relationships, abstraction, mapping guidance<br>full catalogue (`cwec_latest.xml.zip`) downloaded every run (D-065)<br>download fails: the run continues on CVSS alone, and the report says so (D-066) |
| `tbl` | Curated table | Curated table: misconfiguration and secret capabilities and likelihoods (D-021, D-027)<br>gives-nothing and exposure-evidence markers (D-058, D-060)<br>credential type per secret category: cloud, signing or private key, publishing token, service password or token; unknown categories give a service token at lower confidence (D-057, D-071, D-072)<br>OPEN: likelihood values (Q-011) |
| `d5` | Findings with requires and gives | Findings with requires and gives, plus link confidence |
| `s6` | 6. Build chains | Build chains (D-016)<br>A links to B when A gives what B requires<br>CWE links shown as evidence<br>report findings only (D-017)<br>2 to 3 findings by default, configurable (D-018, D-019)<br>no repeated findings, reorderings collapsed (D-029)<br>runtime and build-time chains kept separate (D-028)<br>misconfigurations and secrets can join either kind (D-045)<br>CVEs needing physical access are never steps (D-039)<br>first step needs a starting position; upstream can start either kind (D-032, D-044)<br>must end in an attacker goal (D-025): code execution, read or change data, service down, privilege escalation, credential theft (D-030, D-031)<br>build-time also: code on dev/CI machine, build secrets, tampered output (D-038)<br>an upstream start needs a malicious-package finding (D-067)<br>OPEN: does Trivy flag malicious packages (Q-016) |
| `d6` | Candidate chains: runtime and build-time | Candidate chains, runtime and build-time kept separate (D-028) |
| `s7` | 7. Score and rank chains | Score and rank chains (D-026)<br>score = likelihood × impact, likelihood = product of step likelihoods<br>step likelihood: EPSS, KEV raised to a floor, otherwise fixed per category (D-027)<br>steps needing victim interaction: likelihood reduced (D-040)<br>impact from the final goal, in a fixed order (D-041, D-042)<br>chains whose start isn't available sorted below all others (D-033)<br>link confidence shown separately<br>OPEN: numeric values (Q-011) |
| `d7` | Ranked chains | Chains in score order (D-026) |
| `s8` | 8. Write the report | OPEN: format and layout (Q-023)<br>already required:<br>runtime and build-time chains in one ranked list, each tagged (D-068)<br>secrets redacted (D-013)<br>data gaps and NVD mode stated, including missing CWE data (D-011, D-024, D-066)<br>Trivy version shown, with untested-version and wrong-flag warnings (D-062, D-064)<br>each position marked inferred, inferred from infrastructure code, or overridden (D-036, D-060)<br>ignored paths and left-out hardening findings counted (D-058, D-059)<br>starting position each chain needs shown (D-033)<br>link confidence shown (D-022)<br>readable by technical and non-specialist readers (D-015) |
| `out` | Attack-path report | What the report should help its reader do (D-015) |
