# Attacker model

Which starting positions are available for a run, and how each candidate chain's start and end are judged against them. Based on decisions up to D-073.

Boxes carry short titles. The full detail of each box, with the decisions it rests on, is in the [table below the diagram](#box-details). In the [interactive viewer](viewer.html) the same detail opens when you click a box.

```mermaid
---
config:
  flowchart:
    wrappingWidth: 260
---
flowchart TB
    subgraph A["A. Available starting positions, once per run"]
        direction TB
        deps[/"Runtime packages"/]
        iac[/"Exposure misconfigurations"/]
        mal[/"Malicious-package findings<br/>open: Q-016"/]
        infer["Apply exposure inference rules<br/>open: Q-022"]
        ovq{"Exposure override set?"}
        app["App type sets positions<br/>open: Q-022"]
        per["Per-position on/off"]
        remq{"Remote available?"}
        login["Logged-in user too"]
        local["Local on the host"]
        up["Upstream package"]
        pos[/"Available starting positions"/]

        deps --> infer --> ovq
        iac --> infer
        ovq -->|"yes"| app --> per --> remq
        ovq -->|"no"| remq
        remq -->|"yes"| login --> local
        remq -->|"no"| local
        local --> up --> pos
        mal --> up
    end

    subgraph B["B. How each candidate chain is judged"]
        direction TB
        cand[/"Candidate chain"/]
        goalq{"Ends in an attacker goal?"}
        drop["Not reported"]
        kindq{"Runtime or build-time?"}
        rtg["Runtime goals"]
        btg["Build-time goals"]
        first["Position the first step needs"]
        stq{"Position available?"}
        main["Ranked by score"]
        below["Listed below the rest"]

        cand --> goalq
        goalq -->|"no"| drop
        goalq -->|"yes"| kindq
        kindq -->|"runtime"| rtg --> first
        kindq -->|"build-time"| btg --> first
        first --> stq
        stq -->|"yes"| main
        stq -->|"no"| below
    end

    pos -.->|"checked against"| stq

    classDef decided fill:#e8f1fb,stroke:#2563eb,color:#111
    classDef partial fill:#e8f1fb,stroke:#d97706,stroke-width:2px,color:#111
    classDef open fill:#fff4e5,stroke:#d97706,stroke-dasharray:5 5,color:#111
    classDef data fill:#f3f4f6,stroke:#6b7280,color:#111
    classDef external fill:#ecfdf5,stroke:#059669,color:#111
    class ovq,per,remq,login,local,up,goalq,drop,kindq,rtg,btg,first,stq,main,below decided
    class infer,app partial
    class deps,iac,mal,pos,cand data
```

## Box details

| Box | Title | Detail |
|---|---|---|
| `deps` | Runtime packages | Runtime packages from the report; dev dependencies are ignored for this (D-036) |
| `iac` | Exposure misconfigurations | Misconfigurations the curated table marks as exposure evidence, e.g. AWS-0053 public load balancer (D-060)<br>ignored paths removed first (D-059) |
| `mal` | Malicious-package findings | A finding that a dependency is a known malicious package (D-067)<br>OPEN: does Trivy report these (Q-016) |
| `infer` | Apply exposure inference rules | Misconfiguration evidence can make remote available, labelled inferred from infrastructure code (D-036, D-060)<br>OPEN: the dependency rules, drafted from the juice-shop report (D-043, D-073, Q-022) |
| `ovq` | Exposure override set? | Optional override in config (D-037) |
| `app` | App type sets positions | The app type, if given, sets the positions (D-037)<br>OPEN: app-type → positions table (D-043, Q-022) |
| `per` | Per-position on/off | Per-position on/off applied last; the override beats inference (D-037) |
| `remq` | Remote available? | Remote with no account available? |
| `login` | Logged-in user too | Logged-in user is available whenever remote is (D-035) |
| `local` | Local on the host | Only if inferred or overridden (D-034) |
| `up` | Upstream package | Available only when the report has a malicious-package finding (D-067); starts either kind of chain (D-044) |
| `pos` | Available starting positions | Worked out once per run (D-032)<br>each marked inferred, from IaC, or overridden (D-036, D-060)<br>privileged user is never a starting position (D-056) |
| `cand` | Candidate chain | Candidate chain of 2 or more findings (D-019) |
| `goalq` | Ends in an attacker goal? | Does the last step give an attacker goal? (D-025) |
| `drop` | Not reported | Chains that don't end in a goal are not reported (D-025) |
| `kindq` | Runtime or build-time? | Runtime or build-time chain (D-028); both shown in one ranked list, each tagged (D-068) |
| `rtg` | Runtime goals | Highest impact first (D-030, D-031, D-041): code execution > read sensitive data ≈ change data or code > privilege escalation ≈ credential theft > take the service down<br>privilege escalation is confirmed by high integrity impact (D-069) |
| `btg` | Build-time goals | Highest impact first (D-038, D-042): tampered output = code execution > code on a dev or CI machine > stealing build secrets, then the runtime goals applied to the build |
| `first` | Position the first step needs | CVSS attack vector: network or adjacent = remote, local = local, physical = never a step (D-039)<br>upstream can start either kind of chain (D-044)<br>CVSS privileges: none = that position only, low = logged-in user, high = privileged user (D-056), which no position provides, so that start is never available<br>user interaction required: allowed, lower likelihood (D-040) |
| `stq` | Position available? | Is the position the first step needs in the available set? |
| `main` | Ranked by score | Ranked by score with the other available-start chains (D-026) |
| `below` | Listed below the rest | Still reported, sorted below every chain with an available start, showing the position it needs (D-033) |
