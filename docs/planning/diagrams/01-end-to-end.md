# End-to-end workflow

What the user does before and after open-attack-path, with the tool as one block. Based on decisions up to D-073. Dashed boxes are not decided yet.

Boxes carry short titles. The full detail of each box, with the decisions it rests on, is in the [table below the diagram](#box-details). In the [interactive viewer](viewer.html) the same detail opens when you click a box.

```mermaid
---
config:
  flowchart:
    wrappingWidth: 260
---
flowchart LR
    repo[("Your project repository")]
    trivy["1. You run Trivy on the repo"]
    report[/"Trivy JSON report"/]
    key[/"NVD API key (optional)"/]
    ovr[/"Exposure override (optional)"/]
    ign[/"Paths to ignore (optional)"/]
    tool["2. You run open-attack-path"]
    sources[("NVD, EPSS, CISA KEV,<br/>MITRE CWE")]
    out[/"Attack-path report<br/>OPEN: format and layout, Q-023"/]
    act["3. You read which attack paths<br/>are possible"]

    repo --> trivy --> report --> tool
    key -.-> tool
    ovr -.-> tool
    ign -.-> tool
    tool <-->|"live, every run"| sources
    tool --> out --> act

    classDef decided fill:#e8f1fb,stroke:#2563eb,color:#111
    classDef open fill:#fff4e5,stroke:#d97706,stroke-dasharray:5 5,color:#111
    classDef data fill:#f3f4f6,stroke:#6b7280,color:#111
    classDef external fill:#ecfdf5,stroke:#059669,color:#111
    class trivy,tool,act decided
    class report,key,ovr,ign,out data
    class repo,sources external
```

## Box details

| Box | Title | Detail |
|---|---|---|
| `repo` | Your project repository | The user's own projects (D-006)<br>Trivy scans the repository filesystem, not a container image (D-002) |
| `trivy` | 1. You run Trivy on the repo | `trivy fs --scanners vuln,secret,misconfig --include-dev-deps --format json -o report.json <repo>` (D-001, D-002, D-004, D-064)<br>The tool doesn't run Trivy itself (D-001)<br>Tested against Trivy 0.77.0 (D-063) |
| `report` | Trivy JSON report | One file per run (D-001)<br>SchemaVersion 2 only; a legacy report is refused with a clear message (D-046, D-062)<br>From an untested Trivy version, or none recorded: analysed, with a warning (D-062)<br>Made without the flags above: analysed, and the report says what seems to be missing (D-064) |
| `key` | NVD API key (optional) | With a key, every CVE is fetched from NVD; without one, only gaps (D-012, D-024)<br>Never shown in the report or logs (D-012) |
| `ovr` | Exposure override (optional) | Exposure is inferred from runtime dependencies and exposure misconfigurations (D-036, D-060)<br>The optional override in config sets an app type, plus on/off per starting position, and beats inference (D-037) |
| `ign` | Paths to ignore (optional) | Optional list of paths to ignore in config, empty by default (D-059) |
| `tool` | 2. You run open-attack-path | Static analysis only: never contacts or tests a running system (D-061)<br>Reports chains of two or more findings that end in an attacker goal (D-019, D-025) |
| `sources` | NVD, EPSS, CISA KEV, MITRE CWE | Queried live on every run, no cache (D-010)<br>FIRST EPSS and CISA KEV (D-009)<br>NVD only to fill gaps, or every CVE when a key is set (D-024)<br>MITRE CWE catalogue, downloaded every run (D-065)<br>A failed source doesn't stop the run; the report says what was missing (D-011, D-066) |
| `out` | Attack-path report | Runtime and build-time chains in one ranked list, each tagged (D-068)<br>Ranked by likelihood × impact (D-026)<br>Chains whose start isn't available are listed after the rest (D-033)<br>Secret values fully redacted (D-013)<br>OPEN: format and layout (Q-023) |
| `act` | 3. You read which attack paths are possible | See combined risk, prioritise fixes, explain the risk to non-specialists, learn how chaining works (D-015) |
