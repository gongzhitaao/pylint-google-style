"""gpyguide-review command line; the only place that reads the environment."""

import argparse
import json
import os
import pathlib
import sys
import tomllib

import anthropic

import gpyguide_review
from gpyguide_review._internal import evaluate, pipeline
from gpyguide_review._internal.render import json as render_json
from gpyguide_review._internal.render import text as render_text

_CONFIG = pathlib.Path(".gpyguide/config.toml")
_RULES_DIR = pathlib.Path(".gpyguide/rules")


def main(argv: list[str] | None = None, env: dict | None = None) -> int:
    """Runs the CLI.

    Args:
        argv: Arguments without the program name; default sys.argv[1:].
        env: Environment; default os.environ.

    Returns:
        The exit code.
    """
    argv = sys.argv[1:] if argv is None else argv
    env = os.environ if env is None else env
    is_eval = argv[:1] == ["eval"]
    args = _parser(is_eval).parse_args(argv[1:] if is_eval else argv)
    try:
        return _run(args, _options(args, env), is_eval)
    except ValueError as e:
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
    findings = pipeline.review(opts)
    renderer = render_json if args.format == "json" else render_text
    print(renderer.render(findings))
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
    parser.add_argument("--no-llm", action="store_true")
    parser.add_argument("--model", help="default: $GPYGUIDE_MODEL")
    parser.add_argument("--rules-dir", type=pathlib.Path)
    parser.add_argument("--config", type=pathlib.Path, default=_CONFIG)
    parser.add_argument("--format", choices=["text", "json"], default="text")
    return parser


def _options(args: argparse.Namespace, env: dict) -> pipeline.Options:
    config = (
        tomllib.loads(args.config.read_text(encoding="utf-8"))
        if args.config.is_file()
        else {}
    )
    rules_dir = args.rules_dir or (_RULES_DIR if _RULES_DIR.is_dir() else None)
    return pipeline.Options(
        base=getattr(args, "base", None),
        staged=getattr(args, "staged", False),
        files=tuple(getattr(args, "files", ())),
        rules=tuple(
            gpyguide_review.load_rules(rules_dir, config.get("disable", ()))
        ),
        client=None if args.no_llm else _client(env),
        model=args.model
        or env.get("GPYGUIDE_MODEL")
        or gpyguide_review.DEFAULT_MODEL,
        min_confidence=config.get("min_confidence", 0.7),
        max_findings=config.get("max_findings", 20),
        repo=pathlib.Path("."),
    )


def _client(env: dict) -> anthropic.Anthropic | None:
    key = env.get("ANTHROPIC_API_KEY")
    if not key:
        print(
            "gpyguide-review: ANTHROPIC_API_KEY is not set; "
            "LLM layer skipped, mechanical rules only.",
            file=sys.stderr,
        )
        return None
    return anthropic.Anthropic(
        api_key=key, base_url=env.get("ANTHROPIC_BASE_URL") or None
    )
