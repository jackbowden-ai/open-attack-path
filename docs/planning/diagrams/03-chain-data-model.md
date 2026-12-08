# Chain data model

The things the chain engine works with and how they relate: findings, their weighted CWEs, the capabilities they require and give, the links between findings, the chains made from links, and the starting positions chains begin from. Based on decisions up to D-073.

Boxes list only their fields. The rules for each, with the decisions they rest on, are in the [table below the diagram](#box-details). In the [interactive viewer](viewer.html) the same detail opens when you click a box.

```mermaid
classDiagram
    direction TB

    class Finding {
        kind: vulnerability, misconfiguration or secret
        package: runtime or dev
        requires: capabilities
        gives: capabilities
        likelihood
    }
    class CWE {
        id
        abstraction level
        consequences
        weight for this CVE
    }
    class Capability {
        name
        kind: position, stepping stone or goal
    }
    class StartingPosition {
        remote with no account
        logged-in user
        local on the host
        upstream package
        available: inferred, from IaC, or overridden
    }
    class Link {
        from finding
        to finding
        link confidence
        CWE relationship evidence
    }
    class Chain {
        2 to 3 findings by default, configurable
        runtime or build-time
        start available or not
        likelihood
        impact
        score
    }

    Finding "1" --> "0..*" CWE : vulnerabilities have, each weighted D-022
    CWE --> Capability : consequences give D-020
    Finding --> Capability : requires and gives
    StartingPosition --> Capability : gives before the first step D-032
    Link --> Finding : from and to D-016
    Chain "1" *-- "1..*" Link : made of D-016, D-017
    Chain --> StartingPosition : first step needs D-033
    Chain --> Capability : must end in a goal D-025

    note for StartingPosition "open: Q-016, Q-022"
    note for Chain "open: Q-011"
```

## Box details

| Box | Title | Detail |
|---|---|---|
| `Finding` | Finding | Dropped if its path is on the ignore list (D-059)<br>Vulnerabilities: requires and gives from CVSS v3 or v4 and CWE (D-020, D-054); a CWE consequence counts only if CVSS confirms it (D-051); physical-access CVEs are never steps (D-039)<br>Misconfigurations: curated table keyed by check ID (D-047), fallback by provider and service (D-049); hardening-only checks give nothing (D-058)<br>Secrets: keyed by category (D-048), each giving one of four credential types (D-057, D-071, D-072)<br>Misconfigurations and secrets can join either kind of chain (D-045)<br>Likelihood: EPSS, raised to a floor if on CISA KEV, otherwise fixed per category (D-027), reduced if victim interaction is needed (D-040) |
| `CWE` | CWE | From the MITRE catalogue, downloaded every run (D-065)<br>All of a CVE's CWEs are kept, each weighted by specificity, source and MITRE guidance (D-022)<br>The weight sets link confidence only<br>OPEN: weight values (Q-011) |
| `Capability` | Capability | Capability list (D-050), drafted from the juice-shop report and no longer provisional (D-023, D-073); translation in diagram 06<br>Stepping stones: privileged user (D-056), read files, write files, server-side requests, victim's browser session (D-053), cloud credential, signing or private key, service password or token (D-057), code or package publishing token (D-072)<br>Goals: code execution, read or change data, service down, privilege escalation, credential theft (D-030, D-031)<br>Build-time goals add code on a dev or CI machine, build secret theft, tampered output (D-038)<br>Impact in a fixed order (D-041, D-042) |
| `StartingPosition` | Starting position | Inferred from runtime dependencies and exposure misconfigurations (D-036, D-060), or set by the override: app type, then per position (D-037)<br>Logged-in user available whenever remote is (D-035); local only when inferred or overridden (D-034)<br>Privileged user is never a starting position (D-056)<br>CVSS network or adjacent = remote, local = local (D-039)<br>Upstream starts either kind of chain (D-044), and is available only with a malicious-package finding (D-067)<br>OPEN: does Trivy report malicious packages (Q-016)<br>OPEN: inference rules and app-type table (Q-022) |
| `Link` | Link | A links to B when A gives what B requires (D-016)<br>Confidence from CWE weights, shown separately from the score (D-022, D-026)<br>CWE relationships (CanPrecede, CanFollow) are evidence only (D-016) |
| `Chain` | Chain | Score = likelihood × impact (D-026); likelihood = product of step likelihoods; impact from the final goal<br>Start not available: sorted below all others (D-033)<br>No repeated findings, reorderings collapsed (D-029)<br>Runtime and build-time chains kept separate (D-028), shown in one ranked list, each tagged (D-068)<br>OPEN: numeric values (Q-011) |
