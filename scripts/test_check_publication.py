#!/usr/bin/env python3
"""Tests for the private deny-list and its exact-line exceptions. Every name here is made up.

Usage: python3 scripts/test_check_publication.py
"""
import contextlib
import io
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.dont_write_bytecode = True
import check_publication as check  # noqa: E402

NAMES = ["marlow", "Tarnwick"]
PAGE = "page.md"
WORD = "The ferry reached marlowsby at noon."  # the name falls inside a longer word
PLAIN = "They sat on the marlow beside the river."  # the name as an ordinary word


def entry(name: str, line: str, page: str = PAGE, reason: str = " # reviewed: ordinary word") -> str:
    return f"{check.sha256(name)} {check.sha256(line)} {page}{reason}"


class Repository(unittest.TestCase):
    """Runs the whole check against a small throwaway Git repository."""

    def setUp(self) -> None:
        # A Git hook hands its own repository down in GIT_ variables. Never let these tests reach it.
        clean = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
        patch = mock.patch.dict(os.environ, clean, clear=True)
        patch.start()
        self.addCleanup(patch.stop)
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root, self.private = Path(folder.name, "repo"), Path(folder.name, "private")
        self.root.mkdir()
        self.private.mkdir()
        self.git("init", "-q")
        (self.private / "list.txt").write_text("\n".join(NAMES) + "\n")
        self.write("ALLOWLIST.txt", f"ALLOWLIST.txt\n{PAGE}\nother.md\n")
        self.write("other.md", "Nothing here.\n")

    def git(self, *args: str) -> None:
        subprocess.run(["git", "-c", "user.name=Sample", "-c", "user.email=sample" + "@users.noreply.github.com",
                        "-c", "commit.gpgsign=false", "-c", "core.hooksPath=/dev/null", *args],
                       cwd=self.root, check=True, capture_output=True)

    def write(self, name: str, text: str) -> None:
        (self.root / name).write_text(text)

    def commit(self, message: str = "Update") -> None:
        self.git("add", "-A")
        self.git("commit", "-q", "-m", message)

    def excepted(self, *lines: str) -> None:
        (self.private / "private-exceptions.txt").write_text("# reviewed\n" + "\n".join(lines) + "\n")

    def run_check(self, *args: str, denylist: str | None = None) -> tuple[int, str]:
        out = io.StringIO()
        env = {"PORTFOLIO_PRIVATE_DENYLIST": denylist or str(self.private / "list.txt")}
        with mock.patch.object(check, "ROOT", self.root), mock.patch.dict(os.environ, env), \
                mock.patch.object(sys, "argv", ["check", *args]), contextlib.redirect_stdout(out):
            return check.main(), out.getvalue()

    def assert_passes(self, *args: str) -> None:
        code, out = self.run_check(*args)
        self.assertEqual(code, 0, out)

    def assert_fails(self, text: str, *args: str) -> None:
        code, out = self.run_check(*args)
        self.assertEqual(code, 1, out)
        self.assertIn(text, out)
        for name in NAMES:
            self.assertNotIn(name.lower(), out.lower(), "a private name was printed")


class HarmlessContexts(Repository):
    def test_without_an_exception_both_contexts_fail(self) -> None:
        self.write(PAGE, f"{WORD}\n{PLAIN}\n")
        self.assert_fails(f"{PAGE}:1: private deny-list entry #1")
        self.assert_fails(f"{PAGE}:2: private deny-list entry #1")

    def test_the_reviewed_lines_pass_in_the_page_and_in_its_history(self) -> None:
        self.write(PAGE, f"{WORD}\n{PLAIN}\n")
        self.commit()
        self.write(PAGE, f"A new first line.\n{WORD}\n{PLAIN}\n")
        self.commit()
        self.excepted(entry("marlow", WORD), entry("marlow", PLAIN))
        self.assert_passes()
        self.assert_passes("--history")


class GenuineNames(Repository):
    def setUp(self) -> None:
        super().setUp()
        self.excepted(entry("marlow", WORD), entry("marlow", PLAIN))

    def test_the_name_on_any_other_line_of_the_same_page_fails(self) -> None:
        for line in ("marlow", "Marlow is the client.", "MARLOW", "marlowsby", WORD + " ", " " + PLAIN,
                     WORD.replace("noon", "dusk"), f"{WORD} Marlow came too.", f"{WORD}{PLAIN}"):
            with self.subTest(line=line):
                self.write(PAGE, f"{WORD}\n{PLAIN}\n{line}\n")
                self.assert_fails(f"{PAGE}:3: private deny-list entry #1")

    def test_the_reviewed_line_in_another_file_fails(self) -> None:
        self.write(PAGE, f"{WORD}\n{PLAIN}\n")
        self.write("other.md", f"{PLAIN}\n")
        self.assert_fails("other.md:1: private deny-list entry #1")

    def test_another_private_name_on_a_reviewed_line_fails(self) -> None:
        line = f"{WORD} Tarnwick paid."
        self.write(PAGE, f"{line}\n")
        self.excepted(entry("marlow", line))
        self.assert_fails(f"{PAGE}:1: private deny-list entry #2")

    def test_the_name_in_an_old_version_or_a_commit_message_fails(self) -> None:
        self.write(PAGE, f"{WORD}\n{PLAIN}\nMarlow is the client.\n")
        self.commit()
        self.write(PAGE, f"{WORD}\n{PLAIN}\n")
        self.commit()
        self.assert_passes()
        self.assert_fails(f"history {PAGE}:3: private deny-list entry #1", "--history")

    def test_the_reviewed_line_as_a_commit_message_fails(self) -> None:
        self.write(PAGE, f"{WORD}\n{PLAIN}\n")
        self.commit(PLAIN)
        self.assert_fails("commit metadata: git-log", "--history")


class FailsClosed(Repository):
    def setUp(self) -> None:
        super().setUp()
        self.write(PAGE, f"{WORD}\n")

    def test_bad_exceptions_fail(self) -> None:
        good = entry("marlow", WORD)
        for line, text in ((entry("marlow", WORD, reason=""), "malformed"), ("marlow * page.md # all", "malformed"),
                           (good.replace(PAGE, "two words.md"), "malformed"),
                           (entry("unlisted", WORD), "not on the deny-list")):
            with self.subTest(text=text):
                self.excepted(good, line)
                self.assert_fails(text)

    def test_an_exception_that_matches_nothing_fails(self) -> None:
        self.commit()
        self.excepted(entry("marlow", WORD), entry("marlow", PLAIN))
        self.assert_fails("1 private exception(s) matched nothing", "--history")

    def test_a_missing_list_is_never_a_pass(self) -> None:
        self.excepted(entry("marlow", WORD))
        with self.assertRaises(FileNotFoundError):
            self.run_check(denylist=str(self.private / "gone.txt"))
        (self.private / "list.txt").write_text("")
        code, out = self.run_check()
        self.assertEqual(code, 1)
        self.assertIn("private deny-list not loaded", out)


if __name__ == "__main__":
    unittest.main()
