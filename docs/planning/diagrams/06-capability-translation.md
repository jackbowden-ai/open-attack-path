# Capability translation

How a finding's data becomes the capabilities it requires and gives: CVSS and CWE for dependency vulnerabilities, the curated table for misconfigurations and secrets. All of it uses one capability list, drafted from the juice-shop report and no longer provisional (D-073). Based on decisions up to D-073.

Boxes carry short titles. The full detail of each box, with the decisions it rests on, is in the [table below the diagram](#box-details). In the [interactive viewer](viewer.html) the same detail opens when you click a box.

```mermaid
---
config:
  flowchart:
    wrappingWidth: 260
---
flowchart TB
    subgraph V["Dependency vulnerabilities"]
        direction TB
        v[/"Vulnerability with CVSS and CWEs"/]
        vecq{"Which CVSS vector?<br/>open: Q-025"}
        v3["v3 when present"]
        v4["Otherwise v4"]
        none["No vector: unconfirmed"]
        req["Requires: position,<br/>privileges, interaction"]
        csq{"Client-side CWE?"}
        br["Victim's browser session"]
        kindq{"Each CWE consequence"}
        map["Consequence confirmed<br/>by CVSS impact<br/>open: Q-024"]
        gp["Privilege escalation"]
        authq{"Authentication CWE?"}
        auth["Gives logged-in user"]
        cvss["CVSS impact alone"]

        v --> vecq
        vecq -->|"v3"| v3 --> req
        vecq -->|"v4 only"| v4 --> req
        vecq -->|"none"| none
        req --> csq
        none --> csq
        csq -->|"yes"| br
        csq -->|"no"| kindq
        kindq -->|"specific impact"| map
        kindq -->|"Gain Privileges"| gp
        kindq -->|"Bypass Protection Mechanism"| authq
        authq -->|"yes"| auth
        authq -->|"no"| cvss
        kindq -->|"vague impact"| cvss
    end

    subgraph M["Misconfigurations and secrets"]
        direction TB
        m[/"Misconfiguration or secret"/]
        look["Look up the curated table"]
        hitq{"Entry found?"}
        nothq{"Gives nothing?"}
        noth["Hardening-only: not a step"]
        cur["Capabilities from the entry"]
        cred["Secret: one of four<br/>credential types"]
        gen["Generic provider/service rule"]
        exp["Exposure evidence"]

        m --> look --> hitq
        hitq -->|"yes"| nothq
        nothq -->|"yes"| noth
        nothq -->|"no"| cur
        cur -->|"secret"| cred
        hitq -->|"no"| gen
        hitq -.->|"also checked"| exp
    end

    list[/"Capability list"/]

    req --> list
    br --> list
    map --> list
    gp --> list
    auth --> list
    cvss --> list
    cur --> list
    cred --> list
    gen --> list

    classDef decided fill:#e8f1fb,stroke:#2563eb,color:#111
    classDef partial fill:#e8f1fb,stroke:#d97706,stroke-width:2px,color:#111
    classDef open fill:#fff4e5,stroke:#d97706,stroke-dasharray:5 5,color:#111
    classDef data fill:#f3f4f6,stroke:#6b7280,color:#111
    classDef external fill:#ecfdf5,stroke:#059669,color:#111
    class v3,v4,none,req,csq,br,kindq,gp,authq,auth,cvss,look,hitq,nothq,noth,cur,cred,gen,exp decided
    class vecq,map partial
    class v,m,list data
```

## Box details

| Box | Title | Detail |
|---|---|---|
| `v` | Vulnerability with CVSS and CWEs | Capabilities from CVSS and CWE (D-020)<br>CVSS and CWEs from the report, NVD filling gaps (D-024)<br>CWE consequences from the MITRE catalogue, downloaded every run (D-065); if the download fails, CVSS alone at lower confidence, flagged (D-066) |
| `vecq` | Which CVSS vector? | v3 when present, otherwise v4 (D-054)<br>OPEN: which source's vector when Trivy has several, e.g. NVD and GitHub disagree for express-jwt CVE-2020-15084 (Q-025) |
| `v3` | v3 when present | CVSS v3 vector (D-054) |
| `v4` | Otherwise v4 | VC/VI/VA = impact on the app; SC/SI/SA treated like v3 scope changed (D-054) |
| `none` | No vector: unconfirmed | CWE consequences kept unconfirmed, at reduced link confidence (D-051) |
| `req` | Requires: position, privileges, interaction | Attack vector: network or adjacent = remote, local = local on the host, physical = never a step (D-039)<br>privileges: none = that position only, low = logged-in user, high = privileged user (D-056)<br>user interaction required: allowed, lower likelihood (D-040) |
| `csq` | Client-side CWE? | Seeds CWE-79, 80, 352, 601, 1021, 942 plus their view-1000 descendants (D-053, D-070) |
| `br` | Victim's browser session | Gives control of a victim's browser session, decided by CWE, not by scope changed; can satisfy logged-in user steps, never server code execution (D-053) |
| `kindq` | Each CWE consequence | Each consequence of each CWE (D-022) |
| `map` | Consequence confirmed by CVSS impact | Counts only if CVSS impact confirms it (D-051):<br>Execute code → code execution, if integrity is High<br>Read application data or memory → read sensitive data, if confidentiality ≥ Low<br>Read files → read files, if confidentiality ≥ Low<br>Modify application data or memory → change data or code, if integrity ≥ Low<br>Modify files → write files, if integrity ≥ Low<br>DoS → denial of service, if availability ≥ Low<br>Hide activities, reduce performance → ignored<br>SSRF (CWE-918) → server-side requests (D-050)<br>OPEN: broad Class-level CWEs can give code execution on their own, e.g. CWE-285/863 on express-jwt CVE-2020-15084 (Q-024) |
| `gp` | Privilege escalation | Gain Privileges → privilege escalation, confirmed when CVSS integrity impact is High (D-069) |
| `authq` | Authentication CWE? | Seeds CWE-287, 290, 295, 347, 285, 863, 306, 639, 384 plus their view-1000 descendants (D-055, D-070) |
| `auth` | Gives logged-in user | Authentication bypass gives the logged-in user position (D-055) |
| `cvss` | CVSS impact alone | Lower link confidence (D-052); also for Varies by Context, Other, Unexpected State, Alter Execution Logic<br>confidentiality → read sensitive data; integrity → change data or code; availability → denial of service<br>never code execution, even at High/High/High |
| `m` | Misconfiguration or secret | Not in an ignored path (D-059) |
| `look` | Look up the curated table | Misconfiguration: check ID, normalised to the current form, e.g. DS002 or AVD-DS-0002 → DS-0002 (D-047)<br>Secret: its category, e.g. JWT, AsymmetricPrivateKey (D-048) |
| `hitq` | Entry found? | Is there an entry for this check ID or secret category? |
| `nothq` | Gives nothing? | Hardening-only checks give nothing (D-058) |
| `noth` | Hardening-only: not a step | Not a chain step; counted in the report (D-058) |
| `cur` | Capabilities from the entry | Capabilities from the curated table entry (D-021) |
| `cred` | Secret: one of four credential types | Cloud credential: AWS, Google, Azure, Alibaba<br>Signing or private key: AsymmetricPrivateKey, Age, Symfony<br>Code or package publishing token: GitHub, GitLab, Bitbucket, Npm, PyPI, RubyGems, Clojars, Docker, Maven, Private Packagist, HashiCorp, Pulumi<br>Service password or token: every other category, including JWT<br>(D-057, D-071, D-072)<br>An unknown category gives a service token at lower confidence (D-071) |
| `gen` | Generic provider/service rule | Generic rule for the provider and service, e.g. aws/ec2, dockerfile (D-049), at lower confidence (D-021) |
| `exp` | Exposure evidence | If the entry marks it exposure evidence, it can make the remote position available; not a chain step for this (D-060) |
| `list` | Capability list | Capability list (D-050), no longer provisional (D-073)<br>positions: remote, logged-in user, local on the host, upstream package (D-032)<br>stepping stones: privileged user, read files, write files, server-side requests, victim's browser session, cloud credential, signing or private key, code or package publishing token, service password or token (D-050, D-072)<br>runtime goals: code execution, read sensitive data, change data or code, privilege escalation, credential theft, denial of service (D-030)<br>build-time goals: code on a dev or CI machine, steal build secrets, tamper with the built artifact (D-038) |
