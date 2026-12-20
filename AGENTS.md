# AGENTS.md

beepslang is an engineered language of beeps, with Python tools that parse it, check it, gloss it, generate it
and play it. A Hugo and USWDS learning site is planned: see [docs/SPRINTS.md](docs/SPRINTS.md) for the plan and
the rules every sprint follows.

## Commands

- `make test`, `make lint` (ruff, plus a check that `forms.toml` is up to date) and `make format`.
- `uv run beepslang --help` lists the tools. Use `-k` to pass text written in dictionary keys.
- Always run through `uv run`. Development uses Python 3.15. Code must also run on 3.14, the version Pyodide
  uses; CI tests both.

## Things to know

- `src/beepslang/data/forms.toml` and `coinlog.txt` are generated. After editing any word list or
  `coining.toml`, run `uv run beepslang coin` and commit all three files together. Never edit forms by hand: use
  `beepslang reroll KEY`.
- The lexicon is capped at 750 entries, and the coiner enforces it.
- Store example text in dictionary keys (`robot AGT move.`), never in letters: forms change on recoin.
- Grammar words and content words must never share a shape. `coin.check_shapes` and a test enforce it.
- Nothing the browser needs may depend on a compiled extension that Pyodide lacks. The runtime dependencies are
  lark (pure Python) and NumPy (shipped by Pyodide).
- Workflows: tags in YAML, SHAs in `.github/workflows/actions.lock`. After any workflow change, run
  `gh actions-lock`, `gh actions-lock --verify`, `actionlint`, and
  `uv tool run zizmor==1.33.1 --persona pedantic .github`.
