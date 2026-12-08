# Step decision tree

How one finding becomes a chain step: which rule sets its capabilities, which sets its likelihood, and which kind of chain it can join. Based on decisions up to D-060. The capability rules themselves are in diagram 06.

```mermaid
---
config:
  flowchart:
    wrappingWidth: 600
---
flowchart TB
    f[/"A finding from the report"/]
    ignq{"Path on the<br/>ignore list? (D-059)"}
    ign["Not a step; counted in the report (D-059)"]
    k{"What kind of finding?"}

    nvdq{"Trivy lacks CWEs or a CVSS vector (v3 or v4),<br/>or an NVD key is set? (D-024, D-054)"}
    nvd["Fetch the CVE from NVD (D-024)"]
    vcap["Capabilities from CVSS and CWE (D-020), see diagram 06<br/>requires: attack vector, privileges, user interaction (D-039, D-056)<br/>gives: CWE consequences confirmed by CVSS impact (D-051 to D-055)<br/>every CWE kept, weighted for link confidence (D-022)"]
    avq{"CVSS attack vector is physical?"}
    phys["Not a chain step (D-039)"]
    epq{"Has an EPSS score?"}
    eps["Likelihood = EPSS score (D-027)"]
    kevq{"On the CISA KEV list?"}
    kev["Raise likelihood to the KEV floor (D-027)<br/>OPEN: floor value (Q-011)"]
    cat1["Likelihood fixed for its category (D-027)<br/>e.g. advisories with no CVE<br/>OPEN: values (Q-011)"]
    uiq{"CVSS says user interaction required?"}
    ui["Reduce likelihood by a factor (D-040)<br/>OPEN: factor, and whether it applies<br/>before or after the KEV floor (Q-011)"]
    devq{"Is the package a dev dependency?"}
    bt["Build-time chains only (D-028)"]
    rt["Runtime chains (D-028)<br/>unknown dev status counts as runtime"]

    mtq{"Curated table has an entry for this check ID,<br/>normalised to the current form (D-047),<br/>or this secret category (D-048)?"}
    nothq{"Does the entry give nothing?<br/>hardening-only check (D-058)"}
    noth["Not a step; counted in the report (D-058)"]
    cur["Capabilities from the curated table (D-021)<br/>secrets give a typed credential (D-057), see diagram 06<br/>OPEN: table contents (Q-011, Q-021)"]
    gen["Generic rule for the provider and service,<br/>e.g. aws/ec2 (D-049), lower confidence (D-021)"]
    cat2["Likelihood fixed for its category (D-027)<br/>OPEN: values (Q-011)"]
    both["Runtime and build-time chains (D-045)"]

    done[/"Step ready for chain building:<br/>requires, gives, likelihood, link confidence"/]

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
    class ignq,ign,nothq,noth,k,nvdq,epq,kevq,devq,mtq,avq,uiq,nvd,phys,eps,bt,rt,gen,both decided
    class vcap,kev,cat1,ui,cur,cat2 partial
    class f,done data
```
