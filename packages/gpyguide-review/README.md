# gpyguide-review

`packages/gpyguide-review` is an agent code reviewer for the
[Google Python Style Guide](https://google.github.io/styleguide/pyguide.html).
It reviews the Python lines a change touches: pylint with this repo's plugin
decides the mechanical rules, and one Claude call per changed file judges the
soft ones.  Every finding cites a rule id from the catalog.

Install (from a checkout): `uv sync`, then `uv run gpyguide-review ...`.

Environment:

| Variable             | Meaning                                                   |
|----------------------|-----------------------------------------------------------|
| `ANTHROPIC_API_KEY`  | Key for the LLM layer; unset = mechanical rules only      |
| `ANTHROPIC_BASE_URL` | Optional, e.g. a LiteLLM proxy that speaks Anthropic API  |
| `GPYGUIDE_MODEL`     | Model name (default `claude-sonnet-5-5`); `--model` wins  |

Usage:

```
gpyguide-review                     # merge base with origin/main (or origin/dev)
gpyguide-review --base origin/dev   # explicit base
gpyguide-review --staged --no-llm   # index only, pylint only
gpyguide-review --files a.py b.py   # whole files
gpyguide-review --format json       # for coding agents
gpyguide-review --strict            # exit 1 on findings (default: always 0)
gpyguide-review eval [--rules ID..] # precision / recall on rule examples
```

Rules: one markdown file per rule in
`src/gpyguide_review/rules/google/` (in this package), YAML front matter
(`id`, `source`, `kind: mechanical|soft`, `check: <pylint msg id>|llm`,
`scope: {nodes: [...], paths: [...]}` with nodes from module, function,
class, import, raise, comment;, `severity: nit|should-fix`,
`status: experimental|enabled|retired`) and a body with `Statement:`,
`Question:` (soft rules), `Bad:` and `Good:` (indented code).  A project
adds its own rules in `.gpyguide/rules/*.md` (or `--rules-dir`) and turns
rules off in `.gpyguide/config.toml`:

```toml
disable = ["PYG-3.18-function-length"]
min_confidence = 0.7   # LLM findings below this are dropped
max_findings = 20      # cap on LLM findings per run
```


