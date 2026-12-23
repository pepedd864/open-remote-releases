"""Resolve one public source revision for all platforms and for release promotion."""

from dataclasses import dataclass
import os
from pathlib import Path
import re
import subprocess


REPOSITORY = "pepedd864/open-remote"
NUMBER = r"(?:0|[1-9][0-9]*)"
VERSION = rf"{NUMBER}\.{NUMBER}\.{NUMBER}"
TAG = re.compile(rf"v({VERSION})(?:-(?:beta|rc)\.[1-9][0-9]*)?")
SHA = re.compile(r"[0-9a-f]{40}")


@dataclass(frozen=True)
class Source:
    commit: str
    tag: str
    version: str  # Flutter version including the build number.

    @property
    def app_version(self):
        return self.version.split("+")[0]

    @property
    def build_number(self):
        return self.version.split("+")[1]

    @property
    def url(self):
        return f"https://github.com/{REPOSITORY}/tree/{self.tag or self.commit}"


def resolve(repo, *, tag="", commit="", require_tag=True):
    """Use only local Git objects fetched from the public master and its tags."""
    if tag and commit:
        raise SystemExit("Choose either a source tag or a verification SHA")
    if require_tag and not tag:
        raise SystemExit("A source tag is required for signing and release builds")
    if commit and not SHA.fullmatch(commit):
        raise SystemExit("Use a full lowercase source commit SHA")

    def git(*args):
        return subprocess.run(["git", "-C", str(repo), *args], text=True, check=True,
                              stdout=subprocess.PIPE, stderr=subprocess.PIPE).stdout.strip()

    master = git("rev-parse", "--verify", "refs/heads/master^{commit}")
    if tag:
        match = TAG.fullmatch(tag)
        if not match:
            raise SystemExit("Expected vX.Y.Z, vX.Y.Z-beta.N or vX.Y.Z-rc.N")
        ref = "refs/tags/" + tag
        try:
            if git("cat-file", "-t", ref) != "tag":
                raise SystemExit("Use an annotated source tag")
            commit = git("rev-parse", "--verify", ref + "^{commit}")
        except subprocess.CalledProcessError:
            raise SystemExit("Missing source tag or invalid target") from None
    commit = commit or master
    try:
        if git("cat-file", "-t", commit) != "commit":
            raise SystemExit("Expected a source commit")
        git("merge-base", "--is-ancestor", commit, master)
    except subprocess.CalledProcessError:
        raise SystemExit("The source commit must be on public master") from None

    pubspec = git("show", commit + ":apps/openremote/pubspec.yaml")
    versions = re.findall(r"^version:[ \t]*(.*)$", pubspec, re.MULTILINE)
    if len(versions) != 1 or not re.fullmatch(rf"{VERSION}\+{NUMBER}", versions[0]):
        raise SystemExit("Expected one Flutter version in X.Y.Z+build format")
    source = Source(commit, tag, versions[0])
    if tag and match[1] != source.app_version:
        raise SystemExit("Source tag and Flutter version disagree")
    return source


if __name__ == "__main__":
    source = resolve(
        "source",
        tag=os.environ["INPUT_TAG"],
        commit=os.environ["INPUT_COMMIT"],
        require_tag=os.environ["VERIFY_ONLY"] != "true" or os.environ["LOCAL_SIGNING"] != "false",
    )
    with open(os.environ["GITHUB_OUTPUT"], "a") as out:
        print(f"commit={source.commit}", f"short={source.commit[:12]}",
              f"tag={source.tag}", f"version={source.version}", sep="\n", file=out)
    with open(os.environ["GITHUB_STEP_SUMMARY"], "a") as summary:
        print(f"OpenRemote {source.version} [{source.tag or 'verification'}]({source.url}) "
              f"(`{source.commit}`)", file=summary)
