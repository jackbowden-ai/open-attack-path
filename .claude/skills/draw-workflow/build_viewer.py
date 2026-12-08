"""Build docs/planning/diagrams/viewer.html, the offline interactive viewer for the planning diagrams.

Planning tool, not part of the product. Standard library only. Run from the repo root:

    python -I .claude/skills/draw-workflow/build_viewer.py            # check the records, then build
    python -I .claude/skills/draw-workflow/build_viewer.py --changes  # what changed since each diagram, no build

--changes prints, for each diagram, the decisions newer than its "Based on decisions up to" line and
the IDs it cites that were since answered or superseded, then the text of those new decisions. Use it
instead of reading decisions.md and open-questions.md in full. It does not run Mermaid.

A build first checks the planning records against the diagrams (see check_records) and prints any
warnings; it never needs an image to do that.

For each docs/planning/diagrams/NN-*.md it takes the Mermaid block, swaps the light class colours
for dark ones, and has the Mermaid CLI (through npx, using the local Edge browser) draw it as SVG.
It then writes one self-contained HTML file: the SVGs, the "Box details" tables, and every entry of
decisions.md and open-questions.md, so the viewer can show them on click. Nothing is sent anywhere.
"""

import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parent
ROOT = Path.cwd()
PLANNING = ROOT / "docs" / "planning"
DIAGRAMS = PLANNING / "diagrams"
OUT = DIAGRAMS / "viewer.html"
TEMPLATE = SKILL_DIR / "viewer_template.html"
PUPPETEER = SKILL_DIR / "puppeteer-edge.json"

FONT = '"Segoe UI", system-ui, -apple-system, "Helvetica Neue", Arial, sans-serif'

# Dark versions of the five flowchart classes. The meaning of each colour stays the same as in the sources.
DARK_CLASSDEF = {
    "decided": "fill:#132a46,stroke:#4f8ff7,stroke-width:1.5px,color:#e6edf3",
    "partial": "fill:#132a46,stroke:#f0a033,stroke-width:2.5px,color:#e6edf3",
    "open": "fill:#2b2112,stroke:#f0a033,stroke-width:1.5px,stroke-dasharray:6 4,color:#fbe3b5",
    "data": "fill:#1a1f27,stroke:#6e7681,stroke-width:1px,color:#c9d1d9",
    "external": "fill:#0f2c25,stroke:#3fb68b,stroke-width:1.5px,color:#d3f5e9",
}

MERMAID_CONFIG = {
    "theme": "base",
    "look": "classic",
    "layout": "elk",
    "handDrawnSeed": 1,
    "fontFamily": FONT,
    "themeVariables": {
        "darkMode": True,
        "fontFamily": FONT,
        "fontSize": "15px",
        "background": "#0d1117",
        "primaryColor": "#132a46",
        "primaryTextColor": "#e6edf3",
        "primaryBorderColor": "#4f8ff7",
        "secondaryColor": "#1a1f27",
        "tertiaryColor": "#11161d",
        "mainBkg": "#132a46",
        "nodeBorder": "#4f8ff7",
        "lineColor": "#8b98a9",
        "textColor": "#c9d1d9",
        "titleColor": "#e6edf3",
        "clusterBkg": "#11161d",
        "clusterBorder": "#30363d",
        "edgeLabelBackground": "#1b2129",
        "noteBkgColor": "#2b2112",
        "noteTextColor": "#fbe3b5",
        "noteBorderColor": "#a16207",
        "classText": "#e6edf3",
    },
    "flowchart": {"padding": 18, "nodeSpacing": 45, "rankSpacing": 55},
}

ID_RE = re.compile(r"\b[DQ]-\d{3}\b")
RANGE_RE = re.compile(r"\b([DQ])-(\d{3}) to \1-(\d{3})\b")


def ids_in(text):
    """Every D-/Q- ID in text, with ranges like 'D-051 to D-055' expanded."""
    found = set(ID_RE.findall(text))
    for kind, a, b in RANGE_RE.findall(text):
        found.update(f"{kind}-{n:03d}" for n in range(int(a), int(b) + 1))
    return found


def sort_ids(ids):
    return sorted(ids, key=lambda i: (i[0], int(i[2:])))


# ---------- planning records ----------

def parse_entries(path, kind):
    """Entries '## D-001: title' followed by '- Key: value' lines and indented sub-bullets."""
    entries = {}
    current = None
    in_fence = False
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.startswith("```"):
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        m = re.match(rf"^## ({kind}-\d{{3}}): (.*)$", line)
        if m:
            current = {"kind": kind, "title": m.group(2).strip(), "fields": [], "supersededBy": [], "supersededInPart": [], "_raw": line}
            entries[m.group(1)] = current
            continue
        if line.startswith("## ") or line.strip() == "---":
            current = None
            continue
        if current is None or not line.strip():
            continue
        current["_raw"] += "\n" + line
        top = re.match(r"^- ([A-Za-z][\w /-]*): ?(.*)$", line)
        sub = re.match(r"^\s+[-*] (.*)$", line)
        if top:
            current["fields"].append([top.group(1), top.group(2).strip(), []])
        elif sub and current["fields"]:
            current["fields"][-1][2].append(sub.group(1).strip())
        elif current["fields"]:
            current["fields"][-1][1] += " " + line.strip()
    for e in entries.values():
        for k, v, _ in e["fields"]:
            if k == "Type":
                e["type"] = v
    return entries


def load_records():
    entries = {}
    entries.update(parse_entries(PLANNING / "decisions.md", "D"))
    entries.update(parse_entries(PLANNING / "open-questions.md", "Q"))
    mentions = {}
    for eid, e in entries.items():
        for other in ids_in(e["_raw"]) - {eid}:
            mentions.setdefault(other, set()).add(eid)
        for k, v, _ in e["fields"]:
            if k == "Supersedes":
                key = "supersededInPart" if "in part" in v.lower() else "supersededBy"
                for old in ids_in(v):
                    if old in entries:
                        entries[old][key].append(eid)
    for e in entries.values():
        del e["_raw"]
    return entries, {k: sort_ids(mentions[k]) for k in sort_ids(mentions)}


# ---------- diagram sources ----------

def parse_diagram(path):
    text = path.read_text(encoding="utf-8")
    m = re.search(r"```mermaid\n(.*?)```", text, re.S)
    if not m:
        raise SystemExit(f"{path.name}: no mermaid block")
    mermaid = m.group(1)
    lines = text[: m.start()].splitlines()
    title = next((l[2:].strip() for l in lines if l.startswith("# ")), path.stem)
    paras = [p.strip() for p in "\n".join(l for l in lines if not l.startswith("# ")).split("\n\n") if p.strip()]
    intro = " ".join(paras[0].split()) if paras else ""
    based = re.search(r"Based on decisions up to (D-\d{3})", text)

    details = {}
    sec = re.search(r"^## Box details\s*$(.*?)(?=^## |\Z)", text[m.end():], re.S | re.M)
    if sec:
        for row in sec.group(1).splitlines():
            r = re.match(r"^\|\s*`([^`]+)`\s*\|\s*(.*?)\s*\|\s*(.*?)\s*\|\s*$", row)
            if r:
                details[r.group(1)] = {"title": r.group(2), "lines": [s.strip() for s in re.split(r"<br\s*/?>", r.group(3)) if s.strip()]}

    legend = []
    lg = re.search(r"^\s*subgraph legend\b.*?$(.*?)^\s*end\s*$", mermaid, re.S | re.M)
    if lg:
        legend = re.findall(r"^\s*([A-Za-z_]\w*)\s*[\[\(\{>]", lg.group(1), re.M)

    ids = ids_in(mermaid) | ids_in(" ".join(" ".join(d["lines"]) for d in details.values()))
    num = path.name[:2]
    return {
        "num": num, "file": path.name, "title": title, "intro": intro,
        "basedOn": based.group(1) if based else None, "ids": sort_ids(ids),
        "details": details, "detailed": bool(details), "legend": legend, "_mermaid": mermaid,
    }


def check_details(d):
    """Warn when a diagram with a details table has boxes without a row, or rows without a box."""
    if not d["detailed"]:
        return
    body = d["_mermaid"]
    nodes = set(re.findall(r"^\s*([A-Za-z_]\w*)\s*(?:\[|\(|\{|>)", body, re.M)) - set(d["legend"]) - {"subgraph"}
    nodes |= set(re.findall(r"^\s*class\s+([A-Za-z_]\w*)\s*\{", body, re.M))  # class-diagram boxes
    rows = set(d["details"])
    for n in sorted(nodes - rows):
        print(f"  warning: {d['file']}: box '{n}' has no row in Box details")
    for n in sorted(rows - nodes):
        print(f"  warning: {d['file']}: Box details row '{n}' matches no box")


def num_of(eid):
    return int(eid[2:])


def latest_decision(entries):
    ds = [e for e in entries if e.startswith("D-")]
    return max(ds, key=num_of) if ds else None


def stale_ids(d, entries, mentions):
    """IDs a diagram cites that are no longer current: answered questions, superseded decisions, unknown IDs."""
    out = []
    for i in d["ids"]:
        e = entries.get(i)
        if e is None:
            where = mentions.get(i)
            if i.startswith("Q-") and where:
                out.append(f"{i} is no longer open (mentioned in {', '.join(where)})")
            elif not where:
                out.append(f"{i} is in no planning record (typo?)")
        elif e["supersededBy"]:
            out.append(f"{i} is superseded by {', '.join(e['supersededBy'])}")
        else:
            missing = [n for n in e["supersededInPart"] if n not in d["ids"]]
            if missing:
                out.append(f"check: {i} is superseded in part by {', '.join(missing)}, which the diagram doesn't cite")
    return out


def check_records(diagrams, entries, mentions):
    """Warnings a build prints: table mismatches, stale IDs, diagrams behind the latest decision."""
    latest = latest_decision(entries)
    behind = []
    for d in diagrams:
        check_details(d)
        for msg in stale_ids(d, entries, mentions):
            level, msg = ("check", msg[7:]) if msg.startswith("check: ") else ("warning", msg)
            print(f"  {level}: {d['file']}: {msg}")
        if d["basedOn"] and latest and num_of(d["basedOn"]) < num_of(latest):
            behind.append(d["file"])
        if not d["basedOn"]:
            print(f"  warning: {d['file']}: no 'Based on decisions up to D-xxx' line")
    if behind:
        print(f"  note: {len(behind)} diagram(s) are based on decisions before {latest}; run with --changes")


def report_changes(diagrams, entries, mentions):
    latest = latest_decision(entries)
    print(f"Latest decision: {latest}")
    new_ids = set()
    print("\nPer diagram:")
    for d in diagrams:
        base = num_of(d["basedOn"]) if d["basedOn"] else 0
        new = [i for i in entries if i.startswith("D-") and num_of(i) > base]
        new_ids.update(new)
        stale = stale_ids(d, entries, mentions)
        status = f"new since {d['basedOn']}: {', '.join(new)}" if new else "up to date"
        print(f"  {d['file']}: {status}")
        for msg in stale:
            print(f"    {msg}")
    drawn = set().union(*(set(d["ids"]) for d in diagrams)) if diagrams else set()
    undrawn = [i for i in entries if i.startswith("Q-") and i not in drawn]
    if undrawn:
        print("\nOpen questions not in any diagram:")
        for i in sort_ids(undrawn):
            print(f"  {i}: {entries[i]['title']}")
    if new_ids:
        print("\nNew decisions:")
        for i in sort_ids(new_ids):
            e = entries[i]
            fields = {k: v for k, v, _ in e["fields"]}
            print(f"\n## {i}: {e['title']}")
            for k in ("Area", "Decision", "Supersedes"):
                if fields.get(k) and fields[k].lower() not in ("none", "-", "n/a"):
                    print(f"- {k}: {fields[k]}")


def darken(mermaid):
    def swap(m):
        name = m.group(2)
        if name in DARK_CLASSDEF:
            return f"{m.group(1)}{name} {DARK_CLASSDEF[name]}"
        print(f"  warning: no dark colours for classDef '{name}', kept as is")
        return m.group(0)
    return re.sub(r"^(\s*classDef\s+)(\w+)\s+.*$", swap, mermaid, flags=re.M)


def mmdc_command():
    npx = shutil.which("npx")
    if not npx:
        raise SystemExit("npx not found: install Node.js to render the diagrams")
    return [npx, "-y", "-p", "@mermaid-js/mermaid-cli", "mmdc"]


def render(d, tmp, cfg):
    src = Path(tmp) / f"d{d['num']}.mmd"
    out = Path(tmp) / f"d{d['num']}.svg"
    src.write_text(darken(d["_mermaid"]), encoding="utf-8")
    env = dict(os.environ, PUPPETEER_SKIP_DOWNLOAD="true")
    cmd = mmdc_command() + ["-p", str(PUPPETEER), "-c", str(cfg), "-i", str(src), "-o", str(out),
                            "-I", f"d{d['num']}", "-b", "transparent", "-q"]
    res = subprocess.run(cmd, env=env, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if res.returncode != 0 or not out.exists():
        raise SystemExit(f"{d['file']}: Mermaid CLI failed\n{res.stdout}\n{res.stderr}")
    svg = out.read_text(encoding="utf-8")
    svg = re.sub(r"^<\?xml[^>]*>\s*", "", svg)

    def root(m):
        attrs = re.sub(r'\s(width|style)="[^"]*"', "", m.group(1))
        return f"<svg{attrs}>"
    svg = re.sub(r"<svg(\s[^>]*)>", root, svg, count=1)
    # Drop embedded web fonts: the viewer uses the system font the layout was measured with.
    svg = re.sub(r"@font-face\s*\{[^}]*\}", "", svg)
    return svg


def main():
    # Titles contain characters like "→"; the Windows console code page can't print them.
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    if not DIAGRAMS.is_dir():
        raise SystemExit("Run from the repo root (docs/planning/diagrams not found)")
    entries, mentions = load_records()
    diagrams = [parse_diagram(p) for p in sorted(DIAGRAMS.glob("[0-9][0-9]-*.md"))]
    if "--changes" in sys.argv[1:]:
        report_changes(diagrams, entries, mentions)
        return 0
    check_records(diagrams, entries, mentions)

    with tempfile.TemporaryDirectory() as tmp:
        cfg = Path(tmp) / "mermaid-config.json"
        cfg.write_text(json.dumps(MERMAID_CONFIG), encoding="utf-8")
        with ThreadPoolExecutor(max_workers=3) as pool:
            svgs = list(pool.map(lambda d: render(d, tmp, cfg), diagrams))

    sections = "\n".join(f'<section id="sec-{d["num"]}">{svg}</section>' for d, svg in zip(diagrams, svgs))
    for d in diagrams:
        del d["_mermaid"]
    data = {"diagrams": diagrams, "entries": entries, "mentions": mentions}
    blob = json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")

    html = TEMPLATE.read_text(encoding="utf-8")
    html = html.replace("<!--__SVGS__-->", sections, 1).replace("/*__DATA__*/null", blob, 1)
    OUT.write_text(html, encoding="utf-8", newline="\n")
    kb = OUT.stat().st_size // 1024
    print(f"Wrote {OUT.relative_to(ROOT)} ({kb} KB): {len(diagrams)} diagrams, {len(entries)} decisions and questions")


if __name__ == "__main__":
    sys.exit(main())
