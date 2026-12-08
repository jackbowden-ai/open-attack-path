# Trivy runner (research tooling)

> **Research tooling for planning, not part of the product.** It exists to produce real Trivy reports to plan against (Q-010, D-023, D-043).

A Docker image that runs **Trivy v0.77.0**, pinned by digest, against a repository. It writes a **SchemaVersion 2** JSON report (D-046) using the scan options the planning decisions call for:

| Setting | Value | Why |
|---|---|---|
| Scanners | `vuln,secret,misconfig` | D-003. Trivy's default is `vuln,secret` only. |
| Dev dependencies | included | D-004. Trivy's help says this works for npm, yarn and gradle. Its changelog adds poetry, pnpm and Composer. |
| Package list | all packages | Gives the dependency graph (`Packages`, `DependsOn`). This is already Trivy's default in current versions. Setting it explicitly keeps it on if the default changes again. |
| Format / output | JSON to `/out/report.json` | D-001 |
| Telemetry | off | Trivy otherwise sends anonymous usage data to Aqua. |
| Working directory | empty `/work` | Trivy loads `trivy.yaml`, `.trivyignore` and `trivy-secret.yaml` from its working directory. Running from an empty folder means a scanned repo can't change the settings or hide findings. |

The settings are `TRIVY_*` environment variables in the [`Dockerfile`](Dockerfile). Any of them can be overridden with `-e`, or with a flag after the image name.

## Requirements

Docker, e.g. Docker Desktop on Windows. The commands below are for PowerShell, run from the repository root.

## Verify the image (once, before the first build)

In March 2026, malicious Trivy releases and images were published under real version tags: v0.69.4, and Docker Hub images v0.69.5 and v0.69.6 (CVE-2026-33634 / GHSA-69fq-xp46-6x23). The `Dockerfile` pins the **digest** of `aquasec/trivy:0.77.0`, so a re-pushed tag can't change what gets built. That digest was the same on Docker Hub and GHCR on 2026-12-08.

To check the signature, use the [Trivy docs' keyless cosign command](https://trivy.dev/docs/latest/getting-started/signature-verification/). It needs cosign v3+; cosign v2.4+ also needs `--new-bundle-format`:

```powershell
cosign verify aquasec/trivy:0.77.0@sha256:6c905f47039ccead7e05e9c452b9a880e02d5a410d7eb6b70fa71fd9f7f54a36 `
  --certificate-identity-regexp 'https://github\.com/aquasecurity/trivy/\.github/workflows/.+' `
  --certificate-oidc-issuer "https://token.actions.githubusercontent.com"
```

## Build

```powershell
docker build -t oap-trivy Research/trivy
```

Build before the first scan. Without the image, `docker run ... oap-trivy` looks for `oap-trivy` on Docker Hub and fails with `pull access denied`.

## Scan a repository on this machine

Mount the repo read-only at `/src`, and an output folder at `/out`. The named volume `oap-trivy-cache` keeps Trivy's vulnerability database between runs, so it isn't downloaded every time.

```powershell
docker run --rm `
  -v "C:\path\to\repo:/src:ro" `
  -v "${PWD}\Research\trivy\reports:/out" `
  -v oap-trivy-cache:/cache `
  oap-trivy
```

The report lands in `Research/trivy/reports/report.json`. To give it another name, add `-e TRIVY_OUTPUT=/out/<name>.json`.

## Scan a remote repository

Trivy clones the repository inside the container, so no source mount is needed:

```powershell
docker run --rm `
  -v "${PWD}\Research\trivy\reports:/out" `
  -v oap-trivy-cache:/cache `
  -e TRIVY_OUTPUT=/out/juice-shop.json `
  oap-trivy repo https://github.com/juice-shop/juice-shop
```

`--branch`, `--tag` or `--commit` can follow the URL to pin what's scanned.

## Look at the result

```powershell
python -I .claude/skills/trivy-inspect/inspect_trivy.py Research/trivy/reports/report.json
```

Or run `/trivy-inspect Research/trivy/reports/report.json` in Claude Code.

## Notes

- [`run-log-2026-12-08.txt`](run-log-2026-12-08.txt) records the first build and the Juice Shop scan step by step: commands, timings and what the report contained. That report was the data for decisions D-047 to D-060.
- `reports/` is git-ignored. Reports can contain masked secret matches and lines of code from the scanned repo, so commit one only on purpose, after review (D-013).
- To move to a newer Trivy, change both the tag and the digest in the `Dockerfile`, verify the new image as above, and record the version used against any report kept for planning (Q-005).
- The image runs as root, the base image's default. That's fine for a throwaway scanner, and it avoids permission problems writing to the mounted output folder on Windows.
