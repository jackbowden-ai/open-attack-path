---
name: draw-workflow
description: Draw or update Mermaid diagrams in docs/planning/diagrams/ from the recorded planning decisions — workflow and pipeline flowcharts, plus data-model, sequence, state or decision-tree diagrams when they explain a decision better. Use at the end of every /plan-interview, whenever decisions are added or superseded, or when the user asks for a diagram.
argument-hint: "[area or diagram to draw]"
---

# Draw workflow

Purpose: make the plan visible as well as readable. Diagrams show only what has been decided; gaps are drawn as clearly marked placeholders, which also makes them the agenda for the next interviews.

## Steps

1. **Find what changed** without reading the records in full. Run `python -I .claude/skills/draw-workflow/build_viewer.py --changes` from the repo root. For each diagram it lists the decisions newer than its "Based on decisions up to D-xxx" line, and the IDs it cites that have since been answered or superseded. It also lists open questions no diagram shows, then prints the area, decision and supersedes line of each new decision. It takes under a second and doesn't run Mermaid.
2. **Load only what that needs.** Read the diagrams it names (and any the arguments name). If you need more of an entry than the report shows, get it with Grep (e.g. `^## D-061` with a few lines of context) rather than reading `decisions.md` or `open-questions.md` whole. Read `docs/planning/diagrams/README.md` only when adding a diagram.
3. **Update existing diagrams first.** If a decision fills a dashed OPEN box, changes a stage, or adds an element, edit that diagram and bump its "Based on decisions up to" line. Answered questions lose their OPEN marker. Updates don't need asking.
4. **Consider new diagrams.** Pick the type by what the decisions describe:

   | The decisions describe… | Diagram | Mermaid type |
   |---|---|---|
   | steps, stages, data flowing through | workflow / pipeline | `flowchart` |
   | things and how they relate (finding, capability, chain) | data model | `classDiagram` or `erDiagram` |
   | back-and-forth with external services | interaction | `sequenceDiagram` |
   | the lifecycle of one thing (a run, a finding) | states | `stateDiagram-v2` |
   | a rule with branches (when to call NVD, what to do with a bad report) | decision tree | `flowchart` with `{"…"}` diamond nodes |

   Only add a diagram that shows something the existing ones don't. Draw it without asking first, and say in the pull request and the report what it shows and why it was added; the user reviews it there. Likewise, convert any diagram you touch that still has detail inside its boxes to short titles with a Box details table, without asking.
5. **Write** each new diagram as `docs/planning/diagrams/NN-short-name.md` (next free number). Give it a title, one sentence on what it shows, a "Based on decisions up to D-xxx" line, one Mermaid block with short box titles, and a "Box details" table (see Conventions). Add it to the list in `docs/planning/diagrams/README.md`.
6. **Build and check** (command below). Change existing diagrams with small Edit calls rather than rewriting whole files. The build reports Mermaid syntax errors and these warnings in text, with no image needed: boxes without a Box details row, rows without a box, cited questions that have been answered, superseded decisions, IDs in no record, and a missing "Based on" line. Fix every warning. A `check:` line (a decision superseded in part, without the newer one cited) needs a judgement: cite the newer decision if the box depends on what changed.
   Look at the result only when the layout could have changed. That means a new diagram, boxes or arrows added or removed, or a change to `viewer_template.html`. Then open `viewer.html#NN` in a browser (Chrome DevTools MCP), take **one** screenshot of that diagram, and check for awkwardly split titles, arrows that are hard to follow, or overlaps. For wording changes inside existing boxes or the details table, the build output is enough.
7. **Raise a new pull request.** The user wants this every time diagrams are drawn, following the Git workflow in `CLAUDE.md`.
   - When run from `/plan-interview`, this is the interview's one pull request: no separate approval of the drawing, no second pull request.
   - Fetch, then create a new branch from the latest `origin/main` (e.g. `planning/<area>`). Never reuse a branch whose pull request is open or merged. Uncommitted record changes in the working folder move to the new branch with `git switch -c <branch> origin/main`.
   - If the work depends on a pull request that isn't merged yet (for example it changes the skill or script you are running), that is the one reason to stop. Say which pull request needs merging, and carry on as soon as the user says it is merged.
   - Commit the diagrams (sources and the rebuilt `viewer.html`) together with the planning records changed in the same interview (`decisions.md`, `open-questions.md`, diagrams README).
   - Push the new branch (never force-push) and open a new pull request against `main` that summarises the decisions and diagram changes. Use `gh` if it's installed. Otherwise use the GitHub REST API with the credential Git already stores (`git credential fill` for host `github.com`), passing the token straight into the request and never printing it.
8. **Report** which diagrams were added or updated, what changed in each, which OPEN placeholders remain, and the pull request link.

## Conventions

- Draw only decided content. Undecided parts say `OPEN: Q-xxx`. Never fill them with your own design. If you spot a gap that isn't in `open-questions.md` yet, add it there.
- **Short titles, detail in a table** (agreed 2026-12-08, piloted on diagram 02). A box shows a short title, plus one line listing its open questions (`open: Q-005, Q-006`, or `OPEN: …` for a box that is not decided at all). Everything else goes in a `## Box details` table under the Mermaid block, one row per box, with the decision IDs it rests on:

  ```
  | Box | Title | Detail |
  |---|---|---|
  | `s1` | 1. Load and check the report | SchemaVersion 2 only (D-046)<br>OPEN: tested Trivy versions (Q-005) |
  ```

  The first column is the Mermaid node ID in backticks; separate lines in the Detail cell with `<br>`, and start lines that are not decided with `OPEN:`. The viewer shows the row when the box is clicked, and the build warns about boxes without a row. Legend (`subgraph legend`) boxes need no row. Diagrams not yet converted keep the detail in their boxes until they are.
- Edge labels stay short and may keep their decision ID.
- One Mermaid chart per file.
- Flowcharts reuse the existing styles. Start the block with:

  ```
  ---
  config:
    flowchart:
      wrappingWidth: 260
  ---
  ```

  (`600` in diagrams not yet converted to short titles.)

  and end it with:

  ```
  classDef decided fill:#e8f1fb,stroke:#2563eb,color:#111
  classDef partial fill:#e8f1fb,stroke:#d97706,stroke-width:2px,color:#111
  classDef open fill:#fff4e5,stroke:#d97706,stroke-dasharray:5 5,color:#111
  classDef data fill:#f3f4f6,stroke:#6b7280,color:#111
  classDef external fill:#ecfdf5,stroke:#059669,color:#111
  ```

  Shapes: process `["…"]`, data `[/"…"/]`, external source `[("…")]`, decision `{"…"}`. Quote every label and use `<br/>` for line breaks.
- Other diagram types: mark open parts with notes, e.g. `note for Chain "OPEN: Q-008"` in a class diagram or `Note over Tool,NVD: OPEN Q-002` in a sequence diagram.

## Rendering

From the repo root, after any diagram or planning-record change:

```
python -I .claude/skills/draw-workflow/build_viewer.py
```

- It checks the records against the diagrams (step 6), then rebuilds `docs/planning/diagrams/viewer.html` from every `NN-*.md` diagram, `decisions.md` and `open-questions.md`. The file works offline and is committed. Never edit it by hand: change `viewer_template.html` (page, styles, behaviour) or `build_viewer.py` (dark theme, Mermaid settings) instead.
- Each diagram is drawn as SVG by the same Mermaid CLI, with the ELK layout and a dark theme. The light `classDef` colours in the sources are swapped for dark ones with the same meaning; a new class name needs a dark entry in `DARK_CLASSDEF`.
- Features: pan and zoom (sharp at any zoom), click a box for its Box details row and to trace everything before and after it (flowcharts only), click a D-/Q- ID to read the entry, and "Highlight OPEN" (`O`) to dim everything decided. Links to one box: `viewer.html#02/s5`.
- The output is deterministic: rebuilding unchanged sources gives an identical file, so a PR diff shows only real changes. Don't read `viewer.html` into context; the build's one-line summary and warnings are all you need.
- There are no PNG snapshots any more (dropped 2026-12-08). `docs/explainer.html` links its diagram cards to `viewer.html#NN` instead.
- `puppeteer-edge.json` points the Mermaid CLI at the Microsoft Edge already installed on this machine, so no Chromium download is needed. If Edge isn't at that path, find it and update the file.
- The first run downloads the Mermaid CLI from npm (cached afterwards).
- Render only locally. Never paste diagrams into online renderers: they contain planning details.
