"""Tests for posting reviews to GitLab, against an in-memory GitLab."""

import dataclasses
import io
import json
import re
import urllib.error

import pytest

import gpyguide_review
from gpyguide_review._internal import gitlab
from gpyguide_review._internal.render import gitlab as render_gitlab

BOT, HUMAN = 7, 8
_SHAS = {
    "base_commit_sha": "b" * 40,
    "start_commit_sha": "s" * 40,
    "head_commit_sha": "h" * 40,
}


class _Response(io.BytesIO):
    def __init__(self, data, next_page=""):
        super().__init__(json.dumps(data).encode())
        self.headers = {"X-Next-Page": next_page}


class FakeGitLab:
    """Serves the few MR endpoints publish uses; records every request.

    Lines in placeable ({path: {line, ...}}) accept a diff position; any
    other position is refused with 400, as GitLab does.
    """

    def __init__(self, placeable):
        self.placeable = placeable
        self.discussions = []
        self.requests = []
        self.page_size = 2

    def __call__(self, request, timeout):
        """Answers one urllib request."""
        assert timeout > 0
        assert request.get_header("Private-token") == "tok"
        body = json.loads(request.data) if request.data else None
        url = request.full_url.removeprefix("https://gl/api/v4")
        self.requests.append((request.get_method(), url, body))
        route = re.sub(r"^/projects/[^/]+|\?.*", "", url)
        handler = getattr(self, "_" + request.get_method().lower())
        return handler(route, url, body)

    def note(self, body, author=BOT, resolved=False, individual=False):
        """Adds a discussion with one note; returns the discussion."""
        n = len(self.discussions) + 1
        note = {"id": 100 + n, "body": body, "author": {"id": author}}
        if not individual:
            note["resolved"] = resolved
        self.discussions.append({"id": f"d{n}", "notes": [note]})
        return self.discussions[-1]

    def bodies(self):
        """Returns the first-note bodies of all discussions."""
        return [d["notes"][0]["body"] for d in self.discussions]

    def _get(self, route, url, _):
        if route == "/user":
            return _Response({"id": BOT})
        if route == "/merge_requests/3/versions":
            return _Response([_SHAS, {"head_commit_sha": "old"}])
        page = int(re.search(r"[?&]page=(\d+)", url).group(1))
        start = (page - 1) * self.page_size
        items = self.discussions[start : start + self.page_size]
        more = start + self.page_size < len(self.discussions)
        return _Response(items, str(page + 1) if more else "")

    def _post(self, route, url, body):
        if route.endswith("/notes"):
            return _Response(self.note(body["body"], individual=True))
        pos = body["position"]
        assert {k: pos[k] for k in ("base_sha", "start_sha", "head_sha")} == {
            "base_sha": "b" * 40,
            "start_sha": "s" * 40,
            "head_sha": "h" * 40,
        }
        if pos["new_line"] not in self.placeable.get(pos["new_path"], ()):
            raise urllib.error.HTTPError(
                url, 400, "Bad Request", {}, io.BytesIO(b"bad position")
            )
        return _Response(self.note(body["body"]))

    def _delete(self, route, *_):
        note_id = int(route.rsplit("/", 1)[1])
        self.discussions = [
            d for d in self.discussions if d["notes"][0]["id"] != note_id
        ]
        return _Response(None)

    def _put(self, route, url, body):
        if "resolved=true" in url:
            (d,) = [d for d in self.discussions if route.endswith(d["id"])]
            d["notes"][0]["resolved"] = True
            return _Response(d)
        note_id = int(route.rsplit("/", 1)[1])
        (note,) = [
            d["notes"][0]
            for d in self.discussions
            if d["notes"][0]["id"] == note_id
        ]
        note["body"] = body["body"]
        return _Response(note)


def _finding(rule_id, line, message="msg"):
    return gpyguide_review.Finding(
        rule_id=rule_id,
        path="a.py",
        line=line,
        message=message,
        suggestion="fix it",
        url=f"https://guide/#{rule_id}",
    )


@pytest.fixture(name="root")
def _root(tmp_path):
    """Returns a directory with a.py of four lines."""
    (tmp_path / "a.py").write_text("one\ntwo\n  three\nfour\n")
    return tmp_path


@pytest.fixture(name="fake")
def _fake():
    """Returns a fake GitLab where lines 1-3 of a.py are placeable."""
    return FakeGitLab({"a.py": {1, 2, 3}})


@pytest.fixture(name="client")
def _client(fake):
    """Returns a client of MR 3 in project g/p, served by fake."""
    return gitlab.Client("https://gl/api/v4/", "g/p", 3, "tok", urlopen=fake)


def test_fingerprint_ignores_line_number_and_whitespace(root):
    a = render_gitlab.fingerprint("R", "a.py", "  x =  1")
    assert a == render_gitlab.fingerprint("R", "a.py", "x = 1  ")
    assert a != render_gitlab.fingerprint("S", "a.py", "x = 1")
    assert a != render_gitlab.fingerprint("R", "b.py", "x = 1")
    assert a != render_gitlab.fingerprint("R", "a.py", "x = 2")
    (item,) = json.loads(render_gitlab.render([_finding("R", 3)], root))
    assert item["fingerprint"] == render_gitlab.fingerprint(
        "R", "a.py", "three"
    )
    assert render_gitlab.parse_fingerprint(item["body"]) == item["fingerprint"]


def test_dry_run_payload(root):
    (item,) = json.loads(render_gitlab.render([_finding("R", 2)], root))
    assert item["position"] == {
        "position_type": "text",
        "old_path": "a.py",
        "new_path": "a.py",
        "new_line": 2,
    }
    assert item["body"].startswith("**[R]** msg\n\nSuggestion: fix it")
    assert "[R](https://guide/#R)" in item["body"]


def test_posts_with_latest_version_shas(client, fake, root):
    result = gitlab.publish(client, [_finding("R", 1)], root, "m")
    assert result == gitlab.Result(posted=1, kept=0, resolved=0, unplaced=0)
    assert ("POST", "/projects/g%2Fp/merge_requests/3/discussions") in {
        r[:2] for r in fake.requests
    }
    thread, note = fake.bodies()
    assert thread.startswith("**[R]** msg")
    assert note.startswith(render_gitlab.SUMMARY_MARKER)
    assert "1 finding(s) on `hhhhhhhh` (advisory, never blocks)" in note
    assert "| [R](https://guide/#R) | 1 |" in note
    assert "Model: `m`" in note


def test_rerun_posts_nothing_new(client, fake, root):
    findings = [_finding("R", 1), _finding("S", 2)]
    gitlab.publish(client, findings, root, "m")
    fake.page_size = 1  # forces pagination of the listing
    result = gitlab.publish(client, findings, root, None)
    assert result == gitlab.Result(posted=0, kept=2, resolved=0, unplaced=0)
    assert len(fake.discussions) == 3
    assert "Model: none" in fake.bodies()[-1]


def test_moved_line_keeps_fingerprint(client, fake, root):
    gitlab.publish(client, [_finding("R", 3)], root, None)
    (root / "a.py").write_text("new\none\ntwo\n    three\n")
    fake.placeable["a.py"].add(4)
    result = gitlab.publish(client, [_finding("R", 4)], root, None)
    assert (result.posted, result.kept) == (0, 1)


def test_resolves_only_own_stale_open_threads(client, fake, root):
    gitlab.publish(client, [_finding("R", 1), _finding("S", 2)], root, None)
    fp = render_gitlab.fingerprint("T", "a.py", "one")
    human = fake.note(f"quoted <!-- gpyguide:fp={fp} -->", author=HUMAN)
    result = gitlab.publish(client, [_finding("R", 1)], root, None)
    assert result == gitlab.Result(posted=0, kept=1, resolved=1, unplaced=0)
    resolved = [d["notes"][0].get("resolved") for d in fake.discussions]
    assert resolved == [False, True, None, False]
    assert human["notes"][0]["resolved"] is False
    again = gitlab.publish(client, [_finding("R", 1)], root, None)
    assert again.resolved == 0


def test_unplaceable_lines_go_to_summary(client, fake, root):
    findings = [_finding("R", 1), _finding("S", 4, "far away")]
    result = gitlab.publish(client, findings, root, None)
    assert result == gitlab.Result(posted=1, kept=0, resolved=0, unplaced=1)
    note = fake.bodies()[-1]
    assert "2 finding(s)" in note
    assert "- `a.py:4` **[S]** far away" in note


def test_summary_note_is_updated_in_place(client, fake, root):
    gitlab.publish(client, [_finding("R", 1)], root, None)
    gitlab.publish(client, [], root, None)
    summaries = [
        b for b in fake.bodies() if b.startswith(render_gitlab.SUMMARY_MARKER)
    ]
    assert len(summaries) == 1
    assert "0 finding(s)" in summaries[0]
    assert [r[0] for r in fake.requests if "/notes" in r[1]] == ["POST", "PUT"]


def test_other_api_errors_raise(root):
    def fail(request, timeout):
        raise urllib.error.HTTPError(
            request.full_url, 401, "", {}, io.BytesIO(b"401 Unauthorized")
        )

    client = gitlab.Client("https://gl/api/v4", "g/p", 3, "t", urlopen=fail)
    with pytest.raises(gitlab.GitLabError, match="401 401 Unauthorized"):
        gitlab.publish(client, [], root, None)


def test_cap_holds_back_comments_and_lists_them(client, fake, root):
    findings = [_finding("R", 1), _finding("S", 2), _finding("T", 3, "late")]
    result = gitlab.publish(client, findings, root, None, max_comments=2)
    assert result == gitlab.Result(
        posted=2, kept=0, resolved=0, unplaced=0, capped=1
    )
    note = fake.bodies()[-1]
    assert "Not posted (comment cap reached):" in note
    assert "- `a.py:3` **[T]** late" in note


def test_cap_posts_soft_findings_first(client, fake, root):
    findings = [
        _finding("R", 1),
        dataclasses.replace(_finding("S", 2, "judged"), kind="soft"),
    ]
    result = gitlab.publish(client, findings, root, None, max_comments=1)
    assert (result.posted, result.capped) == (1, 1)
    assert fake.bodies()[0].startswith("**[S]** judged")
    assert "- `a.py:1` **[R]** msg" in fake.bodies()[-1]


def test_cap_counts_kept_threads(client, root):
    gitlab.publish(client, [_finding("R", 1)], root, None)
    findings = [_finding("R", 1), _finding("S", 2)]
    result = gitlab.publish(client, findings, root, None, max_comments=1)
    assert (result.posted, result.kept, result.capped) == (0, 1, 1)


def test_cap_ignores_resolved_threads(client, fake, root):
    gitlab.publish(client, [_finding("R", 1)], root, None)
    fake.discussions[0]["notes"][0]["resolved"] = True  # a human resolved it
    findings = [_finding("R", 1), _finding("S", 2)]
    result = gitlab.publish(client, findings, root, None, max_comments=1)
    assert (result.posted, result.kept, result.capped) == (1, 1, 0)


def _flaky(fake, failures, status, headers):
    """Wraps fake so its first `failures` calls answer status."""
    calls = []

    def urlopen(request, timeout):
        calls.append(request.full_url)
        if len(calls) <= failures:
            raise urllib.error.HTTPError(
                request.full_url, status, "", headers, io.BytesIO(b"slow down")
            )
        return fake(request, timeout)

    return urlopen


def test_retries_when_rate_limited(fake, root):
    waits = []
    urlopen = _flaky(fake, 2, 429, {"Retry-After": "3"})
    client = gitlab.Client(
        "https://gl/api/v4", "g/p", 3, "tok", urlopen, waits.append
    )
    result = gitlab.publish(client, [_finding("R", 1)], root, None)
    assert result.posted == 1
    assert waits == [3.0, 3.0]


def test_gives_up_after_five_tries(fake, root):
    waits = []
    urlopen = _flaky(fake, 99, 503, {})
    client = gitlab.Client(
        "https://gl/api/v4", "g/p", 3, "tok", urlopen, waits.append
    )
    with pytest.raises(gitlab.GitLabError, match="503"):
        gitlab.publish(client, [], root, None)
    assert waits == [1.0, 2.0, 4.0, 8.0]


def test_post_is_not_retried_when_unavailable(fake):
    waits = []
    urlopen = _flaky(fake, 99, 503, {})
    client = gitlab.Client(
        "https://gl/api/v4", "g/p", 3, "tok", urlopen, waits.append
    )
    with pytest.raises(gitlab.GitLabError, match="503"):
        client.call("POST", client.mr_path("/notes"), {"body": "x"})
    assert not waits


def test_gives_up_on_a_long_retry_after(fake, root):
    waits = []
    urlopen = _flaky(fake, 1, 429, {"Retry-After": "3600"})
    client = gitlab.Client(
        "https://gl/api/v4", "g/p", 3, "tok", urlopen, waits.append
    )
    with pytest.raises(gitlab.GitLabError, match="429"):
        gitlab.publish(client, [], root, None)
    assert not waits


def test_replies_to_the_asking_discussion(client, fake, root):
    asked = fake.note("@gpyguide review this", author=HUMAN)["id"]
    gitlab.publish(client, [_finding("R", 1)], root, "m", reply_to=asked)
    method, url, body = fake.requests[-1]
    assert method == "POST"
    assert url.endswith(f"/merge_requests/3/discussions/{asked}/notes")
    assert not body["body"].startswith(render_gitlab.SUMMARY_MARKER)
    assert "| [R](https://guide/#R) | 1 |" in body["body"]
    assert body["body"].endswith("This run: 1 new, 0 still open, 0 resolved.")
    # The reply is the summary: no separate summary note.
    assert not _summaries(fake)
    # The reply is not mistaken for the summary note on the next run.
    gitlab.publish(client, [], root, None)
    assert len(_summaries(fake)) == 1


def test_reply_deletes_an_earlier_summary_note(client, fake, root):
    gitlab.publish(client, [], root, None)
    assert len(_summaries(fake)) == 1
    asked = fake.note("@gpyguide again", author=HUMAN)["id"]
    gitlab.publish(client, [], root, "m", reply_to=asked)
    assert not _summaries(fake)
    assert any(r[0] == "DELETE" for r in fake.requests)


def _summaries(fake):
    return [
        b for b in fake.bodies() if b.startswith(render_gitlab.SUMMARY_MARKER)
    ]


def test_no_reply_without_reply_to(client, fake, root):
    gitlab.publish(client, [], root, None)
    assert not [r for r in fake.requests if "/discussions/" in r[1]]
