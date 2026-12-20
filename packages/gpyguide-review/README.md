# gpyguide-review

`packages/gpyguide-review` is an agent code reviewer for the
[Google Python Style Guide](https://google.github.io/styleguide/pyguide.html).
It reviews the Python lines a change touches: pylint with this repo's plugin
decides the mechanical rules, and one LLM call per changed file judges the
soft ones.  Every finding cites a rule id from the catalog.

Install (from a checkout): `uv sync`, then `uv run gpyguide-review ...`.

The LLM is reached through [LiteLLM](https://docs.litellm.ai/docs/providers),
so any provider works: pick it with a model string, give its credentials in
the provider's usual environment variables.

| Setting                        | Meaning                                                 |
|--------------------------------|---------------------------------------------------------|
| `--model` / `GPYGUIDE_MODEL`   | LiteLLM model (default `anthropic/claude-sonnet-5-5`)   |
| `--api-base` / `--api-key`     | Optional endpoint and key overrides                     |
| provider variables             | e.g. `ANTHROPIC_API_KEY` for `anthropic/...`, `VERTEXAI_PROJECT` and `VERTEXAI_LOCATION` for `vertex_ai/...`, `OPENAI_API_KEY` for `openai/...` |

When the model's credentials are missing, the LLM layer is skipped with a
note on stderr and only the mechanical rules run.

Through a LiteLLM proxy, prefix the proxy's model name with `litellm_proxy/`:

```
export LITELLM_PROXY_API_BASE=https://litellm.example.com
export LITELLM_PROXY_API_KEY="<your-proxy-key>"
GPYGUIDE_MODEL=litellm_proxy/vertex_ai/claude-sonnet-4-6 gpyguide-review
```

The judge answers through a forced tool call, which every provider with tool
calling supports, and marks the system prompt (instructions plus rules) for
prompt caching where the provider supports it.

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

[RULES.md](RULES.md) maps every rule of the guide's sections 2 and 3 to a
check: a pylint message (core, the docparams, docstyle and typing
extensions, or this repo's plugin) for the mechanical rules, the LLM for the
soft ones, and a reason for the few items that are not checked.  The
mechanical layer runs pylint with the settings of Google's
[pylintrc](https://google.github.io/styleguide/pylintrc) that those messages
depend on (80 columns, naming regexes, quote consistency, Google docstrings);
they override the project's pylintrc for the review.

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


