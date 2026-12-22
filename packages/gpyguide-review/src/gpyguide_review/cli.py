"""gpyguide-review command line; the only place that reads the environment."""

import argparse
import json
import os
import pathlib
import sys
import tomllib
from collections.abc import Mapping
from typing import Any

import gpyguide_review
from gpyguide_review._internal import diff
from gpyguide_review._internal import evaluate
from gpyguide_review._internal import gitlab
from gpyguide_review._internal import judge
from gpyguide_review._internal import pipeline
from gpyguide_review._internal.render import gitlab as render_gitlab
from gpyguide_review._internal.render import json as render_json
from gpyguide_review._internal.render import text as render_text

_CONFIG = pathlib.Path(".gpyguide/config.toml")
_RULES_DIR = pathlib.Path(".gpyguide/rules")


def main(argv: list[str] | None = None) -> int:
    """Runs the CLI.

    Args:
        argv: Arguments without the program name; default sys.argv[1:].

    Returns:
        The exit code.
    """
    argv = sys.argv[1:] if argv is None else argv
    is_eval = argv[:1] == ["eval"]
    args = _parser(is_eval).parse_args(argv[1:] if is_eval else argv)
    try:
        return _run(args, _options(args, os.environ), is_eval)
    except (ValueError, gitlab.GitLabError) as e:
        print(f"gpyguide-review: {e}", file=sys.stderr)
        return 2


def _run(
    args: argparse.Namespace, opts: pipeline.Options, is_eval: bool
) -> int:
    """Runs a review or an eval and prints it; returns the exit code."""
    if is_eval:
        record = evaluate.run(opts, args.rules)
        print(
            json.dumps(record, indent=2)
            if args.format == "json"
            else evaluate.render(record)
        )
        return 0
    client = _client(args, os.environ) if args.post else None
    root, files = diff.changed_files(
        opts.repo, opts.base, opts.staged, opts.files
    )
    findings = pipeline.review_files(opts, root, files)[0]
    if args.format == "gitlab":
        print(render_gitlab.render(findings, root))
    else:
        renderer = render_json if args.format == "json" else render_text
        print(renderer.render(findings))
    if client is not None:
        model = opts.llm.model if opts.llm else None
        result = gitlab.publish(
            client,
            findings,
            root,
            model,
            max_comments=_config(args).get("max_comments", 20),
            reply_to=args.reply_to,
        )
        print(f"gpyguide-review: GitLab {result}", file=sys.stderr)
    return 1 if args.strict and findings else 0


def _parser(is_eval: bool) -> argparse.ArgumentParser:
    """Flags of the review command, or of the eval subcommand."""
    parser = argparse.ArgumentParser(
        prog="gpyguide-review" + (" eval" if is_eval else ""),
        description="Review Python changes against the Google style guide.",
    )
    if is_eval:
        parser.add_argument("--rules", nargs="*", default=[])
    else:
        parser.add_argument("--base", help="ref to diff against")
        parser.add_argument("--staged", action="store_true")
        parser.add_argument("--files", nargs="+", default=[])
        parser.add_argument("--strict", action="store_true")
        _gitlab_flags(parser)
    parser.add_argument("--no-llm", action="store_true")
    parser.add_argument(
        "--model",
        help="LiteLLM model string; default: $GPYGUIDE_MODEL, then "
        + gpyguide_review.DEFAULT_MODEL,
    )
    parser.add_argument("--api-base", help="endpoint override")
    parser.add_argument(
        "--api-key", help="key override; prefer the provider's env variable"
    )
    parser.add_argument("--rules-dir", type=pathlib.Path)
    parser.add_argument("--config", type=pathlib.Path, default=_CONFIG)
    parser.add_argument(
        "--format",
        choices=["text", "json"] + ([] if is_eval else ["gitlab"]),
        default="text",
    )
    return parser


def _gitlab_flags(parser: argparse.ArgumentParser) -> None:
    group = parser.add_argument_group("GitLab merge requests")
    group.add_argument(
        "--mr",
        action="store_true",
        help="diff from $CI_MERGE_REQUEST_DIFF_BASE_SHA (or "
        "$CI_MERGE_REQUEST_TARGET_BRANCH_SHA) to HEAD; --base overrides",
    )
    group.add_argument(
        "--post",
        action="store_true",
        help="post findings as MR discussions with $GPYGUIDE_GITLAB_TOKEN",
    )
    group.add_argument("--gitlab-url", help="API root; $CI_API_V4_URL")
    group.add_argument("--project", help="project id; $CI_PROJECT_ID")
    group.add_argument(
        "--mr-iid", type=int, help="MR iid; $CI_MERGE_REQUEST_IID"
    )
    group.add_argument(
        "--reply-to",
        metavar="DISCUSSION_ID",
        help="with --post, also answer this MR discussion with the summary",
    )


def _mr_base(args: argparse.Namespace, env: Mapping[str, str]) -> str | None:
    """The diff base: --base, or in --mr mode the MR's base from CI."""
    base = getattr(args, "base", None)
    if base or not getattr(args, "mr", False):
        return base
    base = env.get("CI_MERGE_REQUEST_DIFF_BASE_SHA") or env.get(
        "CI_MERGE_REQUEST_TARGET_BRANCH_SHA"
    )
    if not base:
        raise ValueError("--mr needs $CI_MERGE_REQUEST_DIFF_BASE_SHA or --base")
    return base


def _client(args: argparse.Namespace, env: Mapping[str, str]) -> gitlab.Client:
    """The MR to post to, from flags, then GitLab CI variables."""
    values = {
        "--gitlab-url": args.gitlab_url or env.get("CI_API_V4_URL"),
        "--project": args.project or env.get("CI_PROJECT_ID"),
        "--mr-iid": args.mr_iid or env.get("CI_MERGE_REQUEST_IID"),
        "$GPYGUIDE_GITLAB_TOKEN": env.get("GPYGUIDE_GITLAB_TOKEN"),
    }
    if missing := [name for name, value in values.items() if not value]:
        raise ValueError("--post needs " + ", ".join(missing))
    url, project, iid, token = values.values()
    return gitlab.Client(url, project, int(iid), token)


def _config(args: argparse.Namespace) -> dict[str, Any]:
    """The project's .gpyguide/config.toml, or {} without one."""
    if not args.config.is_file():
        return {}
    return tomllib.loads(args.config.read_text(encoding="utf-8"))


def _options(
    args: argparse.Namespace, env: Mapping[str, str]
) -> pipeline.Options:
    config = _config(args)
    rules_dir = args.rules_dir or (_RULES_DIR if _RULES_DIR.is_dir() else None)
    return pipeline.Options(
        base=_mr_base(args, env),
        staged=getattr(args, "staged", False),
        files=tuple(getattr(args, "files", ())),
        rules=tuple(
            gpyguide_review.load_rules(rules_dir, config.get("disable", ()))
        ),
        llm=None if args.no_llm else _llm(args),
        min_confidence=config.get("min_confidence", 0.7),
        max_findings=config.get("max_findings", 20),
        repo=pathlib.Path("."),
    )


def _llm(args: argparse.Namespace) -> gpyguide_review.LLM | None:
    """The LLM to judge with, or None when its credentials are missing."""
    model = (
        args.model
        or os.environ.get("GPYGUIDE_MODEL")
        or gpyguide_review.DEFAULT_MODEL
    )
    missing = judge.litellm().validate_environment(
        model, api_key=args.api_key, api_base=args.api_base
    )["missing_keys"]
    # validate_environment checks nothing for LiteLLM's own proxy.
    if model.startswith("litellm_proxy/") and not (
        args.api_base or os.environ.get("LITELLM_PROXY_API_BASE")
    ):
        missing.append("LITELLM_PROXY_API_BASE")
    if missing:
        names = ", ".join(missing)
        print(
            f"gpyguide-review: {names} not set for {model}; "
            "LLM layer skipped, mechanical rules only.",
            file=sys.stderr,
        )
        return None
    return gpyguide_review.LLM(
        model=model, api_base=args.api_base, api_key=args.api_key
    )
