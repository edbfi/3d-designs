# 3d-designs

Parametric 3D-print designs with ready-to-print Bambu Studio projects, one folder per design
and one GitHub release per design.
`CLAUDE.md` is a symlink to this file.

## Where to look

One home per topic. Read it there, change it there, link to it from anywhere else.

| Topic | Home |
|---|---|
| What the repo is, the design list, the folder layout, print-file naming and releases, the licence | [`README.md`](README.md) |
| What to print, assembly, print settings, customising, rebuilding, MakerWorld and licence notes, written for someone printing | `<design>/README.md` |
| Measurements, experiments and decisions, with numbers | `<design>/docs/design-notes.md` |
| Current times, grams and plate counts (generated) | `<design>/docs/build-summary.*` |
| How the model and its build work, and why | the source: its comments, docstrings and `<design>/tools/build.py` |
| The pinned build toolchain: OpenSCAD, build123d and Bambu Studio in Docker, shared by every design | [`tools/docker/`](tools/docker) |
| OpenSCAD for the `openscad` MCP server | [`tools/openscad`](tools/openscad) |
| Publishing a design's release | [`tools/release.sh`](tools/release.sh) |
| Agent setup | [`tools/skills_update.py`](tools/skills_update.py), [`skills-lock.json`](skills-lock.json), [`.claude/settings.json`](.claude/settings.json), [`.mcp.json`](.mcp.json), [`.codex/config.toml`](.codex/config.toml), [`opencode.json`](opencode.json) |
| Worked examples of all of the above: OpenSCAD with a MakerWorld edition, and build123d | [`streaming-lettering/`](streaming-lettering), [`q6a-fan-stand/`](q6a-fan-stand) |

## Modelling

Each design has one source in one toolchain. Never keep the same geometry in two.

- **build123d with text-to-cad, by default.** Model with the `cad` skill, fit against
  real purchased parts (boards, fans, fasteners) from [step.parts](https://step.parts), and make
  dimensioned drawings with `engineering-drawing`. The MakerWorld listing gets the
  design's Bambu Studio projects and a STEP export.
- **OpenSCAD only when the MakerWorld listing should be customisable**: something the person
  printing chooses, such as their own text, a name or a size, set in MakerWorld's Parametric Model
  Maker. The `.scad` is the source and the build generates its MakerWorld edition, as in
  `streaming-lettering`, whose design notes record MakerWorld's limits. Write and check it with
  the `openscad` MCP server.
- Whichever toolchain made it, check the exported mesh with the `cad` skill. It opens an STL or
  3MF in the CAD Viewer and measures overhangs and print orientations.
- Claude Code gets the text-to-cad skills from its project plugin. For Codex, run
  `just skills-install` or
  `DO_NOT_TRACK=1 bunx --bun skills@1.10.1 install --agent codex --frozen-lockfile`
  from the repo root. Both use the
  [text-to-cad CLI](https://github.com/earthtojake/text-to-cad/blob/main/docs/install.md).
  `cad doctor --check` reports its setup.
- Preview a stable text-to-cad release with `just skills-update --check` (exit 1 for an
  available update). Run `just skills-update` in a terminal to review and confirm it.
  Commit `skills-lock.json` and `.claude/settings.json` together. Refresh the Claude
  plugin separately and run `just skills-install` after pulling in other worktrees.
  Save local edits first, as a frozen install overwrites them.
- The `openscad` server is configured for Claude Code, Codex and OpenCode. Trust the repo in
  Codex to load `.codex/config.toml`. If an agent lacks a tool it needs, say so and keep the
  design's toolchain.

## Printing

- Design every part to print without supports in PLA and PETG: pick the print pose, keep
  overhangs within 45° of vertical (chamfers, teardrops), or split it into parts that fit together.
  Measure the overhangs of new or reshaped parts in their print pose with text-to-cad's printing
  check (`cad stl dfm --process printing`, `--candidates` for orientations); bridges and 0.2 mm
  stepped chamfers are fine.
- If a support can't be avoided, use [Support Fins](https://github.com/gittrahan/support-fins)
  and nothing else: no slicer supports, no home-made fins. Run its CLI with bun
  (`bun support-fins.mjs`; it isn't on npm), pinned by commit or checksum in `tools/docker/`.
  Record why in the design notes, with the test-print result.
- A design's build must fail on slicer supports and on Bambu Studio's overhang warnings. Don't
  weaken those checks: if a part with Support Fins trips one, add a narrow exemption to that
  check in the same change, with the reason in a code comment.

## Building

- Run `just` to list optional shortcuts, `just hooks-install` to install Git hooks and
  `just check` to run the manual prek checks. Both the Git hooks and manual checks
  need `prek` 0.5.0 or later and `uv` on your `PATH`. The first run may download Python and just.
- From the repo root, use `just build <design>` or pass the design's `--only` filter as
  the second argument, for example `just build do-guti a1-mini`.
- From the design folder: `../tools/docker/run.sh python3 tools/build.py --jobs 2`.
  Always pass `--jobs 2`: the container is CPU-capped but Python still sees every core.
  `CPUS=2` caps it lower on a fanless board.
- Run one build at a time on a machine, and no `openscad` MCP renders while it runs: every
  container shares one memory budget.
- Builds and MCP renders run memory-capped, and OpenSCAD runs time-limited, so a model whose
  geometry explodes is killed instead of taking the machine down. A part that is killed or times
  out is a geometry bug: after changing a model, export one part through the MCP, or build the
  smallest `--only` project, before a full build, and simplify the geometry. Don't raise `MEMORY`
  or the time limits to get past it.
- Scratch files go in the design's `build/`, not `/tmp`.
- Check the exit status: successful variants are written even when others fail.
- Every design builds in the one image in `tools/docker/`. When a design needs a new tool, add it
  there, not in a per-design image; Python packages go in its `requirements.in`. A toolchain
  change can change any design's output: rebuild every design, commit what changes and
  publish every design's release.
- Never hand-edit generated files. Commit regenerated `templates/`, `makerworld/`,
  `docs/build-summary.*` and `docs/images/` together with the source change that caused them.
- Print files and STEP exports never go in git: the build writes them to `build/release/`,
  named as in [`README.md`](README.md#print-files). After the PR merges, publish them from
  main with `tools/release.sh <design>`.
- New variants of a design are entries in its build script and plates in its existing files,
  not new folders or releases. Only a variant for different hardware gets files of its own
  (see [`README.md`](README.md#print-files)).
- `build/` and `reference/` stay out of git; third-party logos never go in.

## Documentation

Code is the documentation for how things work. Prose is for what code can't say: what to
print, how to assemble it, intent, trade-offs and measured results.

- Keep each topic in its home ([Where to look](#where-to-look)). Link to it; never copy it.
- Don't restate code, list functions or options, or copy defaults into Markdown.
- Don't copy current build figures (times, grams, counts) into READMEs. Design notes may
  keep a measured comparison that backs a decision, but not the current totals.
- No machine-specific notes (host paths, plugin installs, board specs) in the repo.
- No new doc files, changelogs or status reports unless asked.
- Change the owning doc in the same commit as the behaviour, and delete what it replaces.
  A doc that no longer matches the code is a bug.
- Cleanup: on every change that touches a doc, prune stale claims and duplication there.
  Before adding a design or after a large change, review all docs the same way.
  Prefer deleting to rewording.
- Keep the MakerWorld listing, licence and trademark notes.

## Commits

Conventional Commits.
