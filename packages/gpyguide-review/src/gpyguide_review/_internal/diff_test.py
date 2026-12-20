"""Tests for diff parsing and changed-file collection."""

from gpyguide_review import conftest
from gpyguide_review._internal import diff

_DIFF = """\
diff --git a/a.py b/a.py
index 1..2 100644
--- a/a.py
+++ b/a.py
@@ -1,3 +1,4 @@
 one
+two
 three
-four
+FOUR
@@ -10,0 +12,2 @@ def f():
+x
+y
diff --git a/gone.py b/gone.py
--- a/gone.py
+++ /dev/null
@@ -1 +0,0 @@
-bye
"""


def test_parse_keeps_added_lines_only():
    files = diff.parse(_DIFF)
    assert len(files) == 1
    file = files[0]
    assert file.path == "a.py"
    assert file.lines == {2, 4, 12, 13}
    assert file.hunks.startswith("@@ -1,3 +1,4 @@")


def test_changed_files_against_base(repo):
    (repo / "a.py").write_text('"""A."""\n\nX = 1\nY = 2\n')
    (repo / "b.py").write_text("Z = 3\n")
    (repo / "notes.txt").write_text("hi\n")
    conftest.git(repo, "add", "b.py")
    root, files = diff.changed_files(repo, "main", False, ())
    assert root == repo.resolve()
    assert {f.path: f.lines for f in files} == {"a.py": {4}, "b.py": {1}}


def test_changed_files_staged_and_whole_files(repo):
    (repo / "a.py").write_text('"""A."""\n\nX = 2\n')
    assert diff.changed_files(repo, None, True, ())[1] == []
    conftest.git(repo, "add", "a.py")
    (staged,) = diff.changed_files(repo, None, True, ())[1]
    assert staged.lines == {3}
    (whole,) = diff.changed_files(repo, None, False, ("a.py",))[1]
    assert whole.lines == {1, 2, 3}
