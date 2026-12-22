"""Posts a review to a GitLab merge request, idempotently.

A re-run never posts a fingerprint twice, resolves the bot's own open
threads whose finding is gone, and keeps one summary: a note updated in
place, or, for a review someone asked for, a reply to their comment.
"""

from __future__ import annotations

import dataclasses
import json
import pathlib
import time
import urllib.error
import urllib.parse
import urllib.request
from collections.abc import Callable, Sequence
from typing import Any

from gpyguide_review import types
from gpyguide_review._internal.render import gitlab as render_gitlab

_TIMEOUT = 30
_BAD_REQUEST = 400
# Rate-limited: GitLab did not act, so any request is safe to retry.
_RATE_LIMITED = 429
# Briefly unavailable: GitLab may have acted (a POST may have posted), so only
# requests that are safe to repeat are retried.
_UNAVAILABLE = frozenset({502, 503, 504})
_IDEMPOTENT = frozenset({"GET", "PUT"})
_TRIES = 5
# A longer Retry-After would stall the CI job; give up instead.
_MAX_WAIT = 60.0


class GitLabError(RuntimeError):
    """A GitLab API call failed."""

    def __init__(self, method: str, path: str, status: int, detail: str):
        super().__init__(f"GitLab {method} {path}: {status} {detail}")
        self.status = status
        self.retry_after: float | None = None


def _seconds(value: str | None) -> float | None:
    """Retry-After in seconds; None if absent or an HTTP date."""
    try:
        return float(value) if value else None
    except ValueError:
        return None


@dataclasses.dataclass(frozen=True)
class Client:
    """The REST API of one merge request.

    Attributes:
        api_url: The API root, e.g. https://gitlab.com/api/v4.
        project: The project id or URL-encoded path.
        mr_iid: The merge request's iid within the project.
        token: A token of the bot that posts; sent as PRIVATE-TOKEN.
        urlopen: Stands in for urllib.request.urlopen, e.g. in tests;
            None uses urllib.
        sleep: Stands in for time.sleep between retries, e.g. in tests;
            None uses time.sleep.
    """

    api_url: str
    project: str
    mr_iid: int
    token: str = dataclasses.field(repr=False)
    urlopen: Callable[..., Any] | None = None
    sleep: Callable[[float], None] | None = None

    def call(
        self, method: str, path: str, body: dict[str, Any] | None = None
    ) -> tuple[Any, str]:
        """Sends one request.

        Args:
            method: The HTTP method.
            path: Path below the API root, with any query string.
            body: A JSON body, or None.

        Returns:
            The decoded JSON response and the X-Next-Page header.

        A 429, and for GET and PUT also a 502, 503 or 504, is retried up
        to 5 tries, waiting the Retry-After seconds (at most 60), else 1,
        2, 4, 8 s.  A POST is not retried on 5xx: it may have posted.

        Raises:
            GitLabError: The API answered with an error status.
        """
        for attempt in range(_TRIES):
            try:
                return self._call_once(method, path, body)
            except GitLabError as e:
                wait = e.retry_after or 2.0**attempt
                retryable = e.status == _RATE_LIMITED or (
                    e.status in _UNAVAILABLE and method in _IDEMPOTENT
                )
                if not retryable or attempt == _TRIES - 1 or wait > _MAX_WAIT:
                    raise
                (self.sleep or time.sleep)(wait)
        raise AssertionError("unreachable")

    def _call_once(
        self, method: str, path: str, body: dict[str, Any] | None
    ) -> tuple[Any, str]:
        request = urllib.request.Request(
            self.api_url.rstrip("/") + path,
            data=None if body is None else json.dumps(body).encode(),
            method=method,
            headers={
                "PRIVATE-TOKEN": self.token,
                "Content-Type": "application/json",
            },
        )
        urlopen = self.urlopen or urllib.request.urlopen
        try:
            with urlopen(request, timeout=_TIMEOUT) as response:
                data = json.loads(response.read() or b"null")
                return data, response.headers.get("X-Next-Page") or ""
        except urllib.error.HTTPError as e:
            detail = e.read().decode(errors="replace")[:200]
            error = GitLabError(method, path, e.code, detail)
            error.retry_after = _seconds((e.headers or {}).get("Retry-After"))
            raise error from e

    def mr_path(self, suffix: str = "") -> str:
        """Returns the API path of the merge request plus suffix."""
        project = urllib.parse.quote(str(self.project), safe="")
        return f"/projects/{project}/merge_requests/{self.mr_iid}{suffix}"


@dataclasses.dataclass(frozen=True)
class Result:
    """What one publish run did."""

    posted: int
    kept: int
    resolved: int
    unplaced: int
    capped: int = 0


def publish(  # noqa: PLR0913
    client: Client,
    findings: Sequence[types.Finding],
    root: pathlib.Path,
    model: str | None,
    *,
    max_comments: int = 20,
    reply_to: str | None = None,
) -> Result:
    """Syncs the MR's bot discussions and summary note with findings.

    Args:
        client: The merge request to post to.
        findings: The run's findings, with paths relative to root.
        root: Directory the finding paths are relative to.
        model: The LLM that judged the soft rules; None if none did.
        max_comments: Cap on the bot's open line comments for the current
            findings, kept open ones included; the rest go to the summary.
            Soft (LLM) findings take the slots before mechanical ones.
        reply_to: A discussion to answer with the summary, e.g. that of
            the comment which asked for the review.  The reply then
            replaces the standalone summary note, which is deleted if an
            earlier run left one.  None keeps the summary note.

    Returns:
        Counts of what was posted, kept, resolved, left unplaced and
        held back by the cap.

    Raises:
        GitLabError: An API call other than placing a comment failed.
    """
    version = client.call("GET", client.mr_path("/versions"))[0][0]
    shas = {
        "base_sha": version["base_commit_sha"],
        "start_sha": version["start_commit_sha"],
        "head_sha": version["head_commit_sha"],
    }
    bot = client.call("GET", "/user")[0]["id"]
    threads, summary_note = _bot_notes(client, bot)
    posted, unplaced, capped = 0, [], []
    # Soft findings first, so a cap never crowds them out with pylint's.
    payloads = sorted(
        render_gitlab.discussions(findings, root),
        key=lambda item: item["finding"].kind != "soft",
    )
    kept = sum(item["fingerprint"] in threads for item in payloads)
    kept_open = sum(
        not threads[item["fingerprint"]][1]
        for item in payloads
        if item["fingerprint"] in threads
    )
    for item in payloads:
        if item["fingerprint"] in threads:
            continue
        if kept_open + posted >= max_comments:
            capped.append(item["finding"])
            continue
        body = {
            "body": item["body"],
            "position": {**item["position"], **shas},
        }
        try:
            client.call("POST", client.mr_path("/discussions"), body)
            posted += 1
        except GitLabError as e:
            if e.status != _BAD_REQUEST:
                raise
            unplaced.append(item["finding"])
    current = {item["fingerprint"] for item in payloads}
    resolved = 0
    for fp, (discussion_id, is_resolved) in threads.items():
        if fp not in current and not is_resolved:
            path = f"/discussions/{discussion_id}?resolved=true"
            client.call("PUT", client.mr_path(path))
            resolved += 1
    text = render_gitlab.summary(
        findings, unplaced, model, shas["head_sha"], capped=capped
    )
    result = Result(posted, kept, resolved, len(unplaced), len(capped))
    if reply_to:
        # The reply carries the summary; a standalone one would repeat it.
        path = f"/discussions/{reply_to}/notes"
        client.call(
            "POST", client.mr_path(path), {"body": _reply(text, result)}
        )
        if summary_note is not None:
            path = f"/notes/{summary_note}"
            client.call("DELETE", client.mr_path(path))
    elif summary_note is None:
        client.call("POST", client.mr_path("/notes"), {"body": text})
    else:
        path = f"/notes/{summary_note}"
        client.call("PUT", client.mr_path(path), {"body": text})
    return result


def _reply(summary: str, result: Result) -> str:
    """The summary without its marker, and what this run changed."""
    done = f"This run: {result.posted} new, {result.kept} still open"
    done += f", {result.resolved} resolved"
    if result.capped:
        done += f", {result.capped} over the comment cap"
    body = summary.removeprefix(render_gitlab.SUMMARY_MARKER).lstrip("\n")
    return f"{body}\n\n{done}."


def _bot_notes(
    client: Client, bot: int
) -> tuple[dict[str, tuple[str, bool]], int | None]:
    """Finds the bot's fingerprinted threads and its summary note.

    Returns:
        {fingerprint: (discussion id, resolved)} and the summary note id.
    """
    threads, summary_note, page = {}, None, "1"
    while page:
        path = client.mr_path(f"/discussions?per_page=100&page={page}")
        items, page = client.call("GET", path)
        for discussion in items:
            note = discussion["notes"][0]
            if note["author"]["id"] != bot:
                continue
            if render_gitlab.SUMMARY_MARKER in note["body"]:
                summary_note = note["id"]
            elif fp := render_gitlab.parse_fingerprint(note["body"]):
                threads[fp] = (discussion["id"], bool(note.get("resolved")))
    return threads, summary_note
