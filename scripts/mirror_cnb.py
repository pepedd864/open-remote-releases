"""Copy the releases named in the update feed to CNB, which works from mainland China.

Needs CNB_TOKEN (repo-code:rw, repo-release:rw on that repository) and GH_TOKEN.
"""

import base64
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import time
import urllib.error
from urllib.parse import quote, urlsplit
from urllib.request import Request, urlopen

import publish_release as publish

CNB = publish.CNB_REPO
API = f"https://api.cnb.cool/{CNB}/-/releases"
README = f"""# OpenRemote 国内下载 / China Mirror

这里是 OpenRemote 安装包的官方国内镜像，由发布流程自动同步。
Official China mirror for OpenRemote release packages, synced automatically.

- 下载 / Downloads：https://cnb.cool/{CNB}/-/releases
- 说明与反馈 / Docs & Issues：https://github.com/{publish.REPO}
- 源代码 / Source Code：https://github.com/pepedd864/open-remote
"""


def call(method, url, body=None):
    if urlsplit(url).scheme != "https" or urlsplit(url).netloc != "api.cnb.cool":
        raise SystemExit("Refusing to send the CNB token elsewhere")
    headers = {"Authorization": f"Bearer {os.environ['CNB_TOKEN']}", "Accept": "application/json",
               "Content-Type": "application/json", "User-Agent": "OpenRemote-release"}
    data = None if body is None else json.dumps(body).encode()
    with urlopen(Request(url, data, headers, method=method), timeout=60) as response:
        raw = response.read()
    return json.loads(raw) if raw else None


def put(url, file):
    # The address is presigned, so the token must not go with it.
    with file.open("rb") as data:
        request = Request(url, data, {"Content-Length": str(file.stat().st_size),
                                      "Content-Type": "application/octet-stream"}, method="PUT")
        with urlopen(request, timeout=1800) as response:
            response.read()


def push_feed(run=subprocess.check_call):
    """Publish the signed feed to the dedicated mirror branch."""
    secret = base64.b64encode(f"cnb:{os.environ['CNB_TOKEN']}".encode()).decode()
    env = os.environ | {"GIT_CONFIG_COUNT": "1", "GIT_CONFIG_KEY_0": "http.https://cnb.cool/.extraheader",
                        "GIT_CONFIG_VALUE_0": f"Authorization: Basic {secret}", "GIT_TERMINAL_PROMPT": "0"}
    with tempfile.TemporaryDirectory() as folder:
        Path(folder, "README.md").write_text(README)
        shutil.copyfile(publish.SIGNED_FEED, Path(folder, publish.SIGNED_FEED.name))
        def git(*args):
            run(["git", "-C", folder, "-c", "user.name=OpenRemote", "-c", "user.email=noreply@cnb.cool", *args], env=env)
        git("init", "-q", "-b", "main")
        git("add", ".")
        git("commit", "-q", "-m", "Update the feed")
        # This branch only carries the current feed, so its history is not kept.
        git("push", "-q", "--force", f"https://cnb.cool/{CNB}.git", "main")


def patch_body_if_changed(release, expected_body):
    if (release.get("body") or "").strip() != (expected_body or "").strip():
        call("PATCH", f"{API}/{release['id']}", {"body": expected_body})
        print(f"Updated CNB release notes {release.get('tag_name', release['id'])}", flush=True)


def find_or_create(entry):
    tag = entry["tag_name"]
    try:
        release = call("GET", f"{API}/tags/{quote(tag)}")
    except urllib.error.HTTPError as error:
        if error.code != 404:
            raise
        error.close()
        return call("POST", API, {"tag_name": tag, "name": tag, "body": entry["body"], "target_commitish": "main",
                                  "draft": False, "prerelease": entry["prerelease"],
                                  "make_latest": str(not entry["prerelease"]).lower()})
    patch_body_if_changed(release, entry["body"])
    return release


def mirrored(present, name, file, sha256):
    asset = present.get(name)
    if asset is None or asset.get("size") != file.stat().st_size:
        return False
    return (asset.get("hash_algo") or "").lower() != "sha256" or asset.get("hash_value") == sha256


def mirror(entry):
    release = find_or_create(entry)
    present = {asset["name"]: asset for asset in release.get("assets") or []}
    for asset in entry["assets"]:
        name = asset["name"]
        with tempfile.TemporaryDirectory() as folder:
            subprocess.check_call(["gh", "release", "download", entry["tag_name"], "--repo", publish.REPO,
                                   "--pattern", name, "--dir", folder])
            file = Path(folder, name)
            if publish.digest(file) != asset["sha256"]:
                raise SystemExit(f"Checksum differs from the feed: {name}")
            if mirrored(present, name, file, asset["sha256"]):
                continue
            for attempt in range(4):
                try:
                    target = call("POST", f"{API}/{release['id']}/asset-upload-url",
                                  {"asset_name": name, "size": file.stat().st_size, "overwrite": True, "ttl": 0})
                    put(target["upload_url"], file)
                    call("POST", target["verify_url"])
                    break
                except (OSError, urllib.error.HTTPError) as error:
                    if attempt == 3:
                        raise
                    print(f"Retrying {name}: {type(error).__name__}", flush=True)
                    time.sleep(10 * (attempt + 1))
            print(f"Mirrored {entry['tag_name']} {name}", flush=True)


def sync_release_notes(skip_tags=()):
    """Keep release notes on previously mirrored CNB tags in sync with GitHub."""
    github_by_tag = {
        release["tag_name"]: publish.MIRROR_LINKS.sub("", release.get("body") or "")
        for release in publish.list_releases()
        if not release.get("draft")
    }
    page = 1
    while True:
        items = call("GET", f"{API}?page={page}&page_size=100") or []
        for release in items:
            tag = release.get("tag_name")
            if not tag or tag in skip_tags or tag not in github_by_tag:
                continue
            patch_body_if_changed(release, github_by_tag[tag])
        if len(items) < 100:
            break
        page += 1


def sync():
    # Mirror exactly the release set the apps will read. An interrupted upload
    # leaves the previous CNB feed intact; a retry reuses verified assets.
    signed = json.loads(publish.SIGNED_FEED.read_text())
    releases = json.loads(signed["payload"])["releases"]
    if releases != json.loads(publish.UPDATE_FEED.read_text()):
        raise SystemExit("The signed and plain feeds name different releases")
    for release in releases:
        mirror(release)
    sync_release_notes(skip_tags={release["tag_name"] for release in releases})
    push_feed()


if __name__ == "__main__":
    sync()
