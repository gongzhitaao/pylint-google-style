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
GPYGUIDE_MODEL=litellm_proxy/vertex_ai/claude-opus-5-5 gpyguide-review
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
gpyguide-review --mr --post         # GitLab CI: comment on the MR (see GitLab)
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
max_comments = 20      # cap on the bot's line comments per MR (--post)
```

The mechanical rules use Google's pylintrc settings, except the line length:
that is the project's own, the first of pylint's `max-line-length`
(`pyproject.toml`, `.pylintrc`, `pylintrc`, `setup.cfg`), ruff's
`line-length` (`ruff.toml`, `.ruff.toml`, `pyproject.toml`) and black's
`line-length`, else Google's 80.

## GitLab

A CI job on a merge request pipeline runs `gpyguide-review --mr --post` and
posts the findings as line comments from a bot account.  The review is
advisory: the exit code is 0 unless `--strict`, and the job template sets
`allow_failure`.

```
gpyguide-review --mr                  # review the MR's diff, print findings
gpyguide-review --mr --format gitlab  # dry run: the discussions as JSON
gpyguide-review --mr --post           # post them
```

| Flag             | Default from                                                                  |
|------------------|-------------------------------------------------------------------------------|
| `--mr`           | diff base `$CI_MERGE_REQUEST_DIFF_BASE_SHA`, else `$CI_MERGE_REQUEST_TARGET_BRANCH_SHA`; head is HEAD of the checkout; `--base` overrides |
| `--gitlab-url`   | `$CI_API_V4_URL`                                                              |
| `--project`      | `$CI_PROJECT_ID`                                                              |
| `--mr-iid`       | `$CI_MERGE_REQUEST_IID`                                                       |
| token            | `$GPYGUIDE_GITLAB_TOKEN` only (the bot's token, scope `api`)                  |
| `--reply-to`     | none: with `--post`, answer this discussion (e.g. the comment that asked for the review) with the summary, in place of the summary note |

With `--post`, each finding becomes a discussion on its changed line,
positioned against the MR's latest diff version.  The comment has the rule
id, message, suggestion, a link to the guide section and a hidden
fingerprint of rule id, path and line text (whitespace normalized, line
number left out, so moving a line keeps it).  A finding GitLab will not
place on a diff line is listed in the summary note instead.

Re-runs are idempotent.  A fingerprint the bot already posted is never
posted again, and the bot resolves its own open threads whose finding is
gone.  One summary note per MR (counts by rule, the model, the commit) is
updated in place.  With `--reply-to` the summary goes in the reply
instead, and the bot deletes its summary note if an earlier run left one,
so the MR never shows the table twice.  Only notes written by the token's
user count as the bot's.

The job template
[`integrations/gitlab-ci.yml`](integrations/gitlab-ci.yml) runs on every
merge request pipeline.  `include:` it by its raw URL or copy it, then set
masked CI/CD variables: `GPYGUIDE_GITLAB_TOKEN`, `GPYGUIDE_MODEL` and the
provider's credentials.  For a LiteLLM proxy, set `GPYGUIDE_LITELLM_API_KEY`
and `GPYGUIDE_LITELLM_API_BASE`, so the review's key does not clash with a
project's other LiteLLM keys; unset, the job falls back to
`LITELLM_PROXY_API_KEY` and `LITELLM_PROXY_API_BASE`.  Without model
credentials the job runs the mechanical rules only.  Its header shows how to run it only on MRs
labelled `gpyguide` or only by hand (`when: manual`).

gpyguide-review is not on PyPI yet, so the template installs it from this
repo with `uv tool run --from "git+https://...#subdirectory=packages/gpyguide-review"`;
publishing it to PyPI is a follow-up.

In merged results pipelines the checkout is a merge commit, so line
numbers can differ from the MR's diff; run the job on plain MR pipelines.
