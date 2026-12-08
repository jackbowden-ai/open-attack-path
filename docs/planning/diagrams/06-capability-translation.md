# Capability translation

How a finding's data becomes the capabilities it requires and gives: CVSS and CWE for dependency vulnerabilities, the curated table for misconfigurations and secrets. All of it uses one provisional capability list. Based on decisions up to D-060. The list is provisional until checked against a report from one of the user's own projects (Q-010).

```mermaid
---
config:
  flowchart:
    wrappingWidth: 600
---
flowchart TB
    subgraph V["Dependency vulnerabilities"]
        direction TB
        v[/"Vulnerability with CVSS and CWEs from the report,<br/>NVD filling gaps (D-024)"/]
        vecq{"Which CVSS vector? (D-054)"}
        v3["v3 when present"]
        v4["Otherwise v4: VC/VI/VA = impact on the app,<br/>SC/SI/SA treated like v3 scope changed"]
        none["No vector: CWE consequences kept unconfirmed,<br/>at reduced link confidence (D-051)"]
        req["Requires (D-020)<br/>attack vector: network or adjacent = remote, local = local on the host,<br/>physical = never a step (D-039)<br/>privileges: none = that position only, low = logged-in user,<br/>high = privileged user (D-056)<br/>user interaction required: allowed, lower likelihood (D-040)"]
        csq{"Client-side CWE,<br/>XSS or CSRF? (D-053)<br/>OPEN: list (Q-020)"}
        br["Gives: control a victim's browser session<br/>decided by CWE, not by scope changed<br/>can satisfy logged-in user steps,<br/>never server code execution (D-053)"]
        kindq{"Each CWE<br/>consequence (D-022)"}
        map["Counts only if CVSS impact confirms it (D-051)<br/>Execute code → code execution, if integrity is High<br/>Read application data or memory → read sensitive data, if confidentiality ≥ Low<br/>Read files → read files, if confidentiality ≥ Low<br/>Modify application data or memory → change data or code, if integrity ≥ Low<br/>Modify files → write files, if integrity ≥ Low<br/>DoS → denial of service, if availability ≥ Low<br/>Hide activities, reduce performance → ignored<br/>SSRF (CWE-918) → server-side requests (D-050)"]
        gp["Gain privileges → privilege escalation<br/>OPEN: which CVSS impact confirms it (Q-019)"]
        authq{"Authentication<br/>CWE? (D-055)<br/>OPEN: list (Q-020)"}
        auth["Authentication bypass:<br/>gives logged-in user (D-055)"]
        cvss["CVSS impact alone, lower link confidence (D-052)<br/>confidentiality → read sensitive data<br/>integrity → change data or code<br/>availability → denial of service<br/>never code execution, even at High/High/High"]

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
        kindq -->|"Varies by Context, Other,<br/>Unexpected State, Alter Execution Logic"| cvss
    end

    subgraph M["Misconfigurations and secrets"]
        direction TB
        m[/"Misconfiguration or secret,<br/>not in an ignored path (D-059)"/]
        look["Look up the curated table (D-021)<br/>misconfiguration: check ID, normalised to the current form,<br/>e.g. DS002 or AVD-DS-0002 → DS-0002 (D-047)<br/>secret: Category, e.g. JWT, AsymmetricPrivateKey (D-048)"]
        hitq{"Entry found?"}
        nothq{"Gives nothing?<br/>(D-058)"}
        noth["Hardening-only: not a step,<br/>counted in the report (D-058)"]
        cur["Capabilities from the entry (D-021)<br/>a secret gives a typed credential:<br/>cloud, signing or private key, service password or token (D-057)<br/>OPEN: category → type mapping (Q-021)"]
        gen["Generic rule for the provider and service,<br/>e.g. aws/ec2, dockerfile (D-049)<br/>lower confidence (D-021)"]
        exp["If the entry marks it exposure evidence:<br/>can make the remote position available,<br/>not a chain step for this (D-060)"]

        m --> look --> hitq
        hitq -->|"yes"| nothq
        nothq -->|"yes"| noth
        nothq -->|"no"| cur
        hitq -->|"no"| gen
        hitq -.->|"also checked"| exp
    end

    list[/"Provisional capability list (D-050)<br/>positions: remote, logged-in user, local on the host, upstream package (D-032)<br/>stepping stones: privileged user, read files, write files, server-side requests,<br/>victim's browser session, cloud credential, signing or private key, service password or token<br/>runtime goals: code execution, read sensitive data, change data or code,<br/>privilege escalation, credential theft, denial of service (D-030)<br/>build-time goals: code on a dev or CI machine, steal build secrets,<br/>tamper with the built artifact (D-038)"/]

    req --> list
    br --> list
    map --> list
    gp --> list
    auth --> list
    cvss --> list
    cur --> list
    gen --> list

    classDef decided fill:#e8f1fb,stroke:#2563eb,color:#111
    classDef partial fill:#e8f1fb,stroke:#d97706,stroke-width:2px,color:#111
    classDef open fill:#fff4e5,stroke:#d97706,stroke-dasharray:5 5,color:#111
    classDef data fill:#f3f4f6,stroke:#6b7280,color:#111
    classDef external fill:#ecfdf5,stroke:#059669,color:#111
    class vecq,v3,v4,none,req,br,kindq,map,auth,cvss,look,hitq,nothq,noth,gen,exp decided
    class csq,authq,cur partial
    class gp open
    class v,m,list data
```
