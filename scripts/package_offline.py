"""Build every package for offline signing, racing two runner types for the Mac app.

Usage: python3 -B scripts/package_offline.py v0.3.3 OUTPUT_DIR
"""

import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import time
from urllib.error import HTTPError
from urllib.request import HTTPRedirectHandler, ProxyHandler, Request, build_opener
from zipfile import ZipFile

from publish_release import PACKAGES, REPO
from release_source import TAG

MAC = "macos-arm64"
WORKFLOW = f"/repos/{REPO}/actions/workflows/package.yml"
TIME_LIMIT = 90 * 60


def choose(full, spare):
    """Decide from the package jobs of both runs which one supplies the Mac app.

    Each argument maps a target to a job conclusion, or to None while it is pending. A run
    that has ended reports every missing target as "missing". Returns the winner ("full",
    "spare" or None) and whether every package is ready.
    """
    others = [full.get(target) for target in PACKAGES if target != MAC]
    failed = [target for target in PACKAGES if target != MAC and full.get(target) not in (None, "success")]
    if failed:
        raise SystemExit(f"Packages failed: {', '.join(failed)}")
    mac = {"full": full.get(MAC), "spare": spare.get(MAC)}
    winner = next((name for name, result in mac.items() if result == "success"), None)
    if winner is None and None not in mac.values():
        raise SystemExit("Both Mac builds failed")
    return winner, winner is not None and all(result == "success" for result in others)


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args):
        return None


class GitHub:
    def __init__(self):
        reply = subprocess.run(["git", "credential", "fill"], input="protocol=https\nhost=github.com\n\n",
                               capture_output=True, text=True, check=True).stdout
        self.token = next(line[9:] for line in reply.splitlines() if line.startswith("password="))
        self.direct = ProxyHandler({})

    def request(self, method, path, body=None):
        return Request("https://api.github.com" + path, method=method,
                       data=None if body is None else json.dumps(body).encode(),
                       headers={"Authorization": "Bearer " + self.token, "User-Agent": "OpenRemote-release",
                                "Accept": "application/vnd.github+json"})

    def call(self, method, path, body=None):
        with build_opener(self.direct).open(self.request(method, path, body), timeout=30) as reply:
            data = reply.read()
        return json.loads(data) if data else None

    def get(self, path):
        for attempt in range(8):
            try:
                return self.call("GET", path)
            except OSError as error:
                if isinstance(error, HTTPError) and error.code in (401, 404):
                    raise
                time.sleep(5)
        raise SystemExit("GitHub is unreachable")

    def runs(self):
        return {run["id"] for run in self.get(f"{WORKFLOW}/runs?event=workflow_dispatch&per_page=20")["workflow_runs"]}

    def dispatch(self, **inputs):
        before = self.runs()
        # A failed dispatch is not retried because GitHub may already have accepted it.
        self.call("POST", f"{WORKFLOW}/dispatches", {"ref": "master", "inputs": inputs})
        for attempt in range(30):
            time.sleep(4)
            new = self.runs() - before
            if len(new) > 1:
                raise SystemExit(f"Several package runs started at once: {sorted(new)}")
            if new:
                return new.pop()
        raise SystemExit("The package run did not start")

    def jobs(self, run):
        ended = self.get(f"/repos/{REPO}/actions/runs/{run}")["status"] == "completed"
        jobs = self.get(f"/repos/{REPO}/actions/runs/{run}/jobs?per_page=50")["jobs"]
        found = {job["name"].removeprefix("Package "): job["conclusion"] for job in jobs}
        return {target: found.get(target) or ("missing" if ended else None) for target in PACKAGES}

    def cancel(self, run):
        try:
            self.call("POST", f"/repos/{REPO}/actions/runs/{run}/cancel")
        except HTTPError as error:
            if error.code != 409:  # The run has already ended.
                raise

    def artifacts(self, run):
        found = self.get(f"/repos/{REPO}/actions/runs/{run}/artifacts?per_page=50")["artifacts"]
        return {target: item for item in found for target in PACKAGES
                if item["name"].startswith(f"offline-{target}-")}

    def download(self, artifact, output):
        """Fetch one artifact without sending the token to the storage host."""
        archive = output / (artifact["name"] + ".zip")
        for attempt in range(6):
            try:
                try:
                    build_opener(self.direct, NoRedirect).open(
                        self.request("GET", f"/repos/{REPO}/actions/artifacts/{artifact['id']}/zip"), timeout=30)
                    raise SystemExit("GitHub did not return a download address")
                except HTTPError as error:
                    if error.code != 302:
                        raise
                    address = error.headers["Location"]
                with build_opener(self.direct).open(address, timeout=60) as reply, archive.open("wb") as file:
                    shutil.copyfileobj(reply, file, 1 << 20)
                with archive.open("rb") as file:
                    actual = hashlib.file_digest(file, "sha256").hexdigest()
                if "sha256:" + actual == artifact["digest"]:
                    break
            except OSError as error:
                print("retry", artifact["name"], type(error).__name__, flush=True)
                time.sleep(4)
        else:
            raise SystemExit(f"Download failed: {artifact['name']}")
        folder = output / artifact["name"].replace("offline-", "open-remote-", 1)
        folder.mkdir()
        with ZipFile(archive) as package:
            if any("/" in name or "\\" in name for name in package.namelist()):
                raise SystemExit(f"Unexpected path in {artifact['name']}")
            package.extractall(folder)
        archive.unlink()
        print("got", artifact["name"], flush=True)
        return (folder / "SOURCE_COMMIT.txt").read_text().strip()


def main(tag, output):
    if not TAG.fullmatch(tag):
        raise SystemExit("Use a source tag such as v0.3.3")
    output.mkdir(parents=True)
    github = GitHub()
    common = {"verify_only": True, "local_signing": True, "source_tag": tag}
    runs = {"full": github.dispatch(**common, macos_intel=False)}
    try:
        runs["spare"] = github.dispatch(**common, macos_intel_retry=True)
        print("runs", runs, flush=True)
        active = dict(runs)
        deadline = time.monotonic() + TIME_LIMIT
        while True:
            winner, ready = choose(github.jobs(runs["full"]), github.jobs(runs["spare"]))
            if winner == "full" and "spare" in active:
                print("Mac app from the ARM runner, stopping the Intel build", flush=True)
                github.cancel(active.pop("spare"))
            if ready:
                break
            if time.monotonic() > deadline:
                raise SystemExit("Packaging took too long")
            time.sleep(20)
    finally:
        # Stops the losing Mac build, or everything still running after an error.
        for run in runs.values():
            github.cancel(run)
    print("Mac app from", "the ARM runner" if winner == "full" else "the Intel runner", flush=True)
    chosen = github.artifacts(runs["full"])
    chosen[MAC] = github.artifacts(runs[winner])[MAC]
    if set(chosen) != set(PACKAGES):
        raise SystemExit("Some packages are missing")
    commits = {github.download(artifact, output) for artifact in chosen.values()}
    if len(commits) != 1:
        raise SystemExit(f"Packages come from different commits: {sorted(commits)}")
    print("READY", output, commits.pop(), flush=True)


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit(__doc__)
    main(sys.argv[1], Path(sys.argv[2]))
