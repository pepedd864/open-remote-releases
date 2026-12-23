"""Test public tag resolution with a disposable offline Git repository."""
import os
from pathlib import Path
import subprocess
import tempfile
import unittest

from release_source import resolve, Source


class SourceTest(unittest.TestCase):
    def setUp(self):
        repo = tempfile.TemporaryDirectory()
        self.addCleanup(repo.cleanup)
        self.repo = Path(repo.name)
        self.git("init", "-q", "-b", "master")
        self.spec = self.repo / "apps/openremote/pubspec.yaml"
        self.spec.parent.mkdir(parents=True)
        self.release = self.commit("1.2.3+10")
        self.git("tag", "-a", "v1.2.3", "-m", "Release")
        self.latest = self.commit("1.2.4+11")

    def git(self, *args):
        env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
        return subprocess.check_output(
            ["git", "-c", "user.name=Test", "-c", "user.email=test@example.invalid",
             "-c", "commit.gpgSign=false", "-c", "tag.gpgSign=false", *args],
            cwd=self.repo, text=True, env=env).strip()

    def commit(self, version):
        self.spec.write_text(f"name: app\nversion: {version}\n")
        self.git("add", "apps")
        self.git("commit", "-q", "-m", "Update version")
        return self.git("rev-parse", "HEAD")

    def test_pins_historical_tag_even_with_same_named_branch(self):
        self.git("branch", "v1.2.3")
        self.assertEqual(resolve(self.repo, tag="v1.2.3"), Source(self.release, "v1.2.3", "1.2.3+10"))

    def test_verify_master_or_commit_only(self):
        self.assertEqual(resolve(self.repo, require_tag=False).commit, self.latest)
        self.assertEqual(resolve(self.repo, commit=self.release, require_tag=False).commit, self.release)
        for args in ({}, {"commit": self.release}, {"tag": "v1.2.3", "commit": self.release},
                     {"commit": self.release[:12], "require_tag": False},
                     {"commit": self.git("rev-parse", "refs/tags/v1.2.3"), "require_tag": False}):
            with self.subTest(args=args), self.assertRaises(SystemExit):
                resolve(self.repo, **args)

    def test_rejects_bad_tag_and_version(self):
        self.git("tag", "-a", "v1.2.9", "-m", "Wrong version")
        self.git("tag", "v1.2.4")
        for tag in ("v1.2.9", "v1.2.4", "v1.2.8", "refs/tags/v1.2.3", "v1.02.3",
                    "v1.2.3^{}", "v1.2.3-rc.0", "v1.2.3\nextra=true"):
            with self.subTest(tag=tag), self.assertRaises(SystemExit):
                resolve(self.repo, tag=tag)

    def test_rejects_side_branch_even_when_checked_out(self):
        self.git("switch", "-q", "-c", "topic")
        other = self.commit("1.2.5+12")
        self.git("tag", "-a", "v1.2.5", "-m", "Not merged")
        with self.assertRaisesRegex(SystemExit, "public master"):
            resolve(self.repo, tag="v1.2.5")
        with self.assertRaisesRegex(SystemExit, "public master"):
            resolve(self.repo, require_tag=False, commit=other)

    def test_preview_tag_and_malformed_metadata(self):
        for tag in ("v1.2.4-beta.1", "v1.2.4-rc.2"):
            self.git("tag", "-a", tag, "-m", "Preview")
            self.assertEqual(resolve(self.repo, tag=tag).version, "1.2.4+11")
        for invalid in ("1.2.5", "1.2.5+02", "1.2.5+12\nversion: 1.2.5+13"):
            self.commit(invalid)
            with self.assertRaisesRegex(SystemExit, "Flutter version"):
                resolve(self.repo, require_tag=False)


if __name__ == "__main__":
    unittest.main()
