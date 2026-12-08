# Step decision tree

How one finding becomes a chain step: which rule sets its capabilities, which sets its likelihood, and which kind of chain it can join. Based on decisions up to D-073. The capability rules themselves are in diagram 06.

Boxes carry short titles. The full detail of each box, with the decisions it rests on, is in the [table below the diagram](#box-details). In the [interactive viewer](viewer.html) the same detail opens when you click a box.

```mermaid
---
config:
  flowchart:
    wrappingWidth: 260
---
flowchart TB
    f[/"A finding from the report"/]
    ignq{"Path on the<br/>ignore list?"}
    ign["Not a step, counted"]
    k{"What kind of finding?"}

    nvdq{"Gaps in Trivy's data,<br/>or NVD key set?"}
    nvd["Fetch the CVE from NVD"]
    vcap["Capabilities from CVSS and CWE"]
    avq{"Attack vector physical?"}
    phys["Not a chain step"]
    epq{"Has an EPSS score?"}
    eps["Likelihood = EPSS"]
    kevq{"On CISA KEV?"}
    kev["Raise to the KEV floor<br/>open: Q-011"]
    cat1["Fixed likelihood per category<br/>open: Q-011"]
    uiq{"User interaction required?"}
    ui["Reduce likelihood<br/>open: Q-011"]
    devq{"Dev dependency?"}
    bt["Build-time chains only"]
    rt["Runtime chains"]

    mtq{"In the curated table?"}
    nothq{"Gives nothing?"}
    noth["Not a step, counted"]
    cur["Capabilities from the table"]
    gen["Generic provider/service rule"]
    cat2["Fixed likelihood per category<br/>open: Q-011"]
    both["Runtime and build-time chains"]

    done[/"Step ready for chain building"/]

    f --> ignq
    ignq -->|"yes"| ign
    ignq -->|"no"| k
    k -->|"dependency vulnerability"| nvdq
    nvdq -->|"yes"| nvd --> vcap
    nvdq -->|"no"| vcap
    vcap --> avq
    avq -->|"yes"| phys
    avq -->|"no"| epq
    epq -->|"yes"| eps --> kevq
    kevq -->|"yes"| kev --> uiq
    kevq -->|"no"| uiq
    epq -->|"no"| cat1 --> uiq
    uiq -->|"yes"| ui --> devq
    uiq -->|"no"| devq
    devq -->|"yes"| bt --> done
    devq -->|"no or unknown"| rt --> done

    k -->|"misconfiguration or secret"| mtq
    mtq -->|"yes"| nothq
    nothq -->|"yes"| noth
    nothq -->|"no"| cur --> cat2
    mtq -->|"no"| gen --> cat2
    cat2 --> both --> done

    classDef decided fill:#e8f1fb,stroke:#2563eb,color:#111
    classDef partial fill:#e8f1fb,stroke:#d97706,stroke-width:2px,color:#111
    classDef open fill:#fff4e5,stroke:#d97706,stroke-dasharray:5 5,color:#111
    classDef data fill:#f3f4f6,stroke:#6b7280,color:#111
    classDef external fill:#ecfdf5,stroke:#059669,color:#111
    class ignq,ign,nothq,noth,k,nvdq,epq,kevq,devq,mtq,avq,uiq,nvd,phys,eps,bt,rt,gen,both,vcap,cur decided
    class kev,cat1,ui,cat2 partial
    class f,done data
```

## Box details

| Box | Title | Detail |
|---|---|---|
| `f` | A finding from the report | A dependency vulnerability, misconfiguration or secret (D-003) |
| `ignq` | Path on the ignore list? | Paths listed in config are dropped before analysis; the list is empty by default (D-059) |
| `ign` | Not a step, counted | Not a chain step; counted in the report (D-059) |
| `k` | What kind of finding? | Dependency vulnerabilities take the CVSS and CWE route; misconfigurations and secrets take the curated-table route (D-020, D-021) |
| `nvdq` | Gaps in Trivy's data, or NVD key set? | Fetch from NVD when Trivy lacks CWEs or a CVSS vector (v3 or v4), or for every CVE when a key is set (D-024, D-054) |
| `nvd` | Fetch the CVE from NVD | Fetch the CVE record from the NVD API (D-024) |
| `vcap` | Capabilities from CVSS and CWE | See diagram 06 (D-020)<br>requires: attack vector, privileges, user interaction (D-039, D-056)<br>gives: CWE consequences confirmed by CVSS impact (D-051 to D-055, D-069, D-070)<br>every CWE kept, weighted for link confidence (D-022) |
| `avq` | Attack vector physical? | From the CVSS attack vector (D-039) |
| `phys` | Not a chain step | Physical-access CVEs are never chain steps (D-039) |
| `epq` | Has an EPSS score? | Score from FIRST EPSS, queried every run (D-009, D-010) |
| `eps` | Likelihood = EPSS | Likelihood is the EPSS score (D-027) |
| `kevq` | On CISA KEV? | CISA Known Exploited Vulnerabilities list, queried every run (D-009, D-010) |
| `kev` | Raise to the KEV floor | Raise the likelihood to a minimum if on KEV (D-027)<br>OPEN: floor value (Q-011) |
| `cat1` | Fixed likelihood per category | Likelihood fixed for its category, e.g. advisories with no CVE (D-027)<br>OPEN: values (Q-011) |
| `uiq` | User interaction required? | From the CVSS user-interaction metric (D-040) |
| `ui` | Reduce likelihood | Reduce likelihood by a factor (D-040)<br>OPEN: factor, and whether it applies before or after the KEV floor (Q-011) |
| `devq` | Dev dependency? | From Trivy's `Dev` flag on the package (D-004, D-028) |
| `bt` | Build-time chains only | Dev dependencies join build-time chains only (D-028) |
| `rt` | Runtime chains | Runtime chains (D-028); unknown dev status counts as runtime |
| `mtq` | In the curated table? | Misconfiguration: check ID, normalised to the current form (D-047)<br>Secret: its category (D-048) |
| `nothq` | Gives nothing? | Hardening-only checks give nothing (D-058) |
| `noth` | Not a step, counted | Not a chain step; counted in the report (D-058) |
| `cur` | Capabilities from the table | Capabilities from the curated table (D-021); see diagram 06<br>secrets give one of four credential types (D-057, D-071, D-072); an unknown category gives a service token at lower confidence (D-071) |
| `gen` | Generic provider/service rule | Generic rule for the provider and service, e.g. aws/ec2 (D-049), at lower confidence (D-021) |
| `cat2` | Fixed likelihood per category | Likelihood fixed for its category (D-027)<br>OPEN: values (Q-011) |
| `both` | Runtime and build-time chains | Misconfigurations and secrets can join either kind of chain (D-045) |
| `done` | Step ready for chain building | Requires, gives, likelihood, link confidence |
