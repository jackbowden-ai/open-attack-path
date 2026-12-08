# RESEARCH TOOLING for open-attack-path planning. NOT part of the product.
#
# Runs Trivy against a repository with the scan options the planning decisions
# need (D-002 to D-004) and writes a SchemaVersion 2 JSON report (D-046) to
# /out/report.json. Usage: see README.md next to this file.
#
# The base image is pinned by digest, not only by tag. In March 2026 malicious
# Trivy images (v0.69.5, v0.69.6) were pushed to Docker Hub under real-looking
# tags (CVE-2026-33634 / GHSA-69fq-xp46-6x23); a digest can't be re-pointed.
# This digest is the multi-platform index of aquasec/trivy:0.77.0 and was
# identical on Docker Hub and ghcr.io/aquasecurity/trivy on 2026-12-08.
# Verify its signature before the first build (README.md, "Verify the image").
FROM aquasec/trivy:0.77.0@sha256:6c905f47039ccead7e05e9c452b9a880e02d5a410d7eb6b70fa71fd9f7f54a36

# Every Trivy flag can be set as TRIVY_<FLAG_NAME>; command-line flags still
# override these. Scan options from D-003 and D-004 (all three scanners, dev
# dependencies included, full package list for the dependency graph).
ENV TRIVY_SCANNERS=vuln,secret,misconfig
ENV TRIVY_INCLUDE_DEV_DEPS=true
ENV TRIVY_LIST_ALL_PKGS=true
ENV TRIVY_FORMAT=json
ENV TRIVY_OUTPUT=/out/report.json
ENV TRIVY_CACHE_DIR=/cache

# Don't send anonymous usage data to Aqua, and don't print update notices.
ENV TRIVY_DISABLE_TELEMETRY=true
ENV TRIVY_SKIP_VERSION_CHECK=true

# Trivy loads trivy.yaml, .trivyignore and trivy-secret.yaml from its working
# directory. Run from an empty directory so the scanned repository can't
# change the scan settings or hide findings.
WORKDIR /work

# The base image's entrypoint is `trivy`. By default, scan a repository
# mounted read-only at /src. To scan a remote repository instead, pass a
# command such as: repo https://github.com/<owner>/<name>
CMD ["fs", "/src"]
