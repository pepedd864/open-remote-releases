"""Promote a successful OpenRemote build and refresh its Homebrew cask."""

import hashlib
from http.client import HTTPSConnection
import json
import os
from pathlib import Path
import plistlib
import re
import shutil
import subprocess
import sys
from urllib.parse import urlencode
from zipfile import ZipFile


PACKAGES = {
    "windows-x64": ("open-remote-windows-x64.zip", "open-remote-windows-x64-setup.exe"),
    "macos-arm64": ("open-remote-macos-arm64.zip", "open-remote-macos-arm64.dmg"),
    "linux-x64": ("open-remote-linux-x64.deb", "open-remote-ffmpeg-source.zip"),
    "android-preview": ("open-remote-android.apk", "open-remote-android-preview.apk"),
    "ios-unsigned-preview": ("open-remote-ios.ipa",),
    "web-and-linux-server": (
        "open-remote-web.tar.gz",
        "open-remote-server-linux-amd64.tar.gz",
        "open-remote-server-linux-arm64.tar.gz",
    ),
}
MAC_PACKAGE = PACKAGES["macos-arm64"][0]
CASK = Path("Casks/open-remote.rb")
UPDATE_FEED = Path(".github/update-feed.json")
REPO = "pepedd864/open-remote-releases"
VERSION = r"(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)"


def gh(*args, capture=False):
    return subprocess.check_output(["gh", *args], text=True) if capture else subprocess.check_call(["gh", *args])


def digest(path):
    with path.open("rb") as file:
        return hashlib.file_digest(file, "sha256").hexdigest()


def collect_packages(version):
    dist = Path("publish-dist")
    dist.mkdir()
    sources = set()
    for target, filenames in PACKAGES.items():
        matches = list(Path("artifacts").glob(f"open-remote-{target}-*"))
        if len(matches) != 1:
            raise SystemExit(f"Expected exactly one artifact for {target}")
        artifact = matches[0]
        revision = (artifact / "SOURCE_COMMIT.txt").read_text().strip()
        if not re.fullmatch("[0-9a-f]{40}", revision) or artifact.name != f"open-remote-{target}-{revision[:12]}":
            raise SystemExit(f"Invalid source revision in {artifact.name}")
        sources.add(revision)
        for filename in filenames:
            src = artifact / filename
            if not src.is_file() or src.is_symlink() or not src.stat().st_size:
                raise SystemExit(f"Missing or empty release file: {filename}")
            shutil.copyfile(src, dist / filename)
    if len(sources) != 1:
        raise SystemExit("The packages come from different source revisions")

    with ZipFile(dist / "open-remote-windows-x64.zip") as archive:
        for path in ("OpenRemoteDesktopHelper.exe", "open-remote.exe", "ffmpeg/avcodec-62.dll",
                     "ffmpeg/avutil-60.dll", "ffmpeg/licenses/COPYING.LGPLv2.1"):
            archive.getinfo(path)
    android, legacy = PACKAGES["android-preview"]
    if digest(dist / android) != digest(dist / legacy):
        raise SystemExit("Android packages differ")
    with ZipFile(dist / android) as archive:
        archive.getinfo("lib/arm64-v8a/libopenremote_viewer_core.so")
        for path in archive.namelist():
            if path.startswith("lib/") and not path.startswith("lib/arm64-v8a/"):
                raise SystemExit(f"Unexpected Android ABI: {path}")
    with ZipFile(dist / "open-remote-ios.ipa") as archive:
        archive.getinfo("Payload/Runner.app/Runner")
    with ZipFile(dist / "open-remote-ffmpeg-source.zip") as archive:
        archive.getinfo("COPYING.LGPLv2.1")
        archive.getinfo("scripts/windows-ffmpeg.patch")
        if not any(re.fullmatch(r"ffmpeg-[0-9.]+\.tar\.xz", f) for f in archive.namelist()):
            raise SystemExit("Missing FFmpeg source tarball")
    with ZipFile(dist / MAC_PACKAGE) as archive:
        info = plistlib.loads(archive.read("OpenRemote.app/Contents/Info.plist"))
    if info["CFBundleShortVersionString"] != version:
        raise SystemExit("The release version must match the macOS app version")

    (dist / "SOURCE_COMMIT.txt").write_text(sources.pop() + "\n")
    sums = "".join(f"{digest(file)}  {file.name}\n" for file in sorted(dist.iterdir()))
    (dist / "SHA256SUMS.txt").write_text(sums)
    return sorted(dist.iterdir())


def list_releases():
    raw = gh("api", f"repos/{REPO}/releases?per_page=100", "--paginate", "--slurp", capture=True)
    return [release for page in json.loads(raw) for release in page]


def find_release(tag):
    return next((release for release in list_releases() if release["tag_name"] == tag), None)


def upload_asset(release_id, file):
    path = f"/repos/{REPO}/releases/{release_id}/assets?{urlencode({'name': file.name})}"
    headers = {
        "Authorization": f"Bearer {os.environ['GH_TOKEN']}",
        "Content-Type": "application/octet-stream",
        "Content-Length": str(file.stat().st_size),
        "User-Agent": "OpenRemote-release",
    }
    connection = HTTPSConnection("uploads.github.com", timeout=120)
    try:
        with file.open("rb") as contents:
            connection.request("POST", path, contents, headers)
            response = connection.getresponse()
            data = response.read()
        if response.status != 201:
            raise SystemExit(f"Could not upload {file.name}: HTTP {response.status} {data.decode()}")
        asset = json.loads(data)
        print(f"Uploaded {asset['name']}", flush=True)
        return asset
    finally:
        connection.close()


def write_cask(version, mac_asset):
    checksum = mac_asset["digest"].removeprefix("sha256:")
    CASK.parent.mkdir(exist_ok=True)
    CASK.write_text(f'''# Generated by the OpenRemote release workflow.
cask "open-remote" do
  version "{version}"
  sha256 "{checksum}"

  url "https://github.com/{REPO}/releases/download/v#{{version}}/{MAC_PACKAGE}"

  name "OpenRemote"
  desc "Self-hosted remote desktop client"
  homepage "https://github.com/{REPO}"

  depends_on arch: :arm64

  app "OpenRemote.app"
end
''')


def feed_entry(release, assets):
    return {
        "tag_name": release["tag_name"],
        "prerelease": release["prerelease"],
        "body": release.get("body") or "",
        "assets": [{"name": name} for name in sorted(assets)],
    }


def write_update_feed(release, assets):
    previous = json.loads(UPDATE_FEED.read_text()) if UPDATE_FEED.exists() else []
    entries = [entry for entry in previous if entry["prerelease"] != release["prerelease"]]
    entries.append(feed_entry(release, assets))
    save_update_feed(entries)


def save_update_feed(entries):
    entries.sort(key=lambda entry: entry["prerelease"])
    UPDATE_FEED.write_text(json.dumps(entries, ensure_ascii=False, indent=2) + "\n")


def sync_update_feed():
    # Keep, for every installable package, the newest release that carries it,
    # so an Android-only release does not hide the latest desktop build (and
    # vice versa). Clients skip entries without their own package.
    feed_packages = (
        PACKAGES["macos-arm64"][0],
        PACKAGES["windows-x64"][0],
        *PACKAGES["android-preview"],
    )
    current = {}
    for release in list_releases():
        version = re.fullmatch("v" + VERSION, release["tag_name"])
        if release["draft"] or version is None:
            continue
        assets = {asset["name"] for asset in release["assets"]}
        number = tuple(map(int, version.groups()))
        for package in feed_packages:
            if package not in assets:
                continue
            key = (release["prerelease"], package)
            if key not in current or number > current[key][0]:
                current[key] = (number, release, assets)
    entries = {}
    for number, release, assets in current.values():
        entries[(release["prerelease"], number)] = feed_entry(release, assets)
    save_update_feed([entries[key] for key in sorted(entries, reverse=True)])


def main():
    version = os.environ["RELEASE_VERSION"]
    preview = os.environ["RELEASE_PREVIEW"] == "true"
    if not re.fullmatch(VERSION, version):
        raise SystemExit("Use a numeric version such as 0.1.0")
    if CASK.exists():
        prior = re.search(r'^  version "([0-9.]+)"$', CASK.read_text(), re.MULTILINE)
        if prior and tuple(map(int, version.split("."))) < tuple(map(int, prior[1].split("."))):
            raise SystemExit("The cask already points to a newer version")

    files = collect_packages(version)
    tag = "v" + version
    draft_id = os.environ.get("RELEASE_DRAFT_ID", "")
    if draft_id and not re.fullmatch(r"[0-9]+", draft_id):
        raise SystemExit("The draft release ID must be numeric")
    status = json.loads(gh("api", f"repos/{REPO}/releases/{draft_id}", capture=True)) if draft_id else find_release(tag)
    if status is None:
        body = os.environ.get("RELEASE_NOTES", "").strip()
        if not body:
            body = "从下方下载适合你设备的安装包。安装和使用方法见仓库首页。"
        status = json.loads(gh("api", f"repos/{REPO}/releases", "--method", "POST",
                              "-f", f"tag_name={tag}", "-f", f"name={tag}",
                              "-f", f"body={body}", "-F", "draft=true", capture=True))
        print(f"Draft release ID: {status['id']}", flush=True)
    if status["tag_name"] != tag:
        raise SystemExit("The draft release tag must match the requested version")
    if not status["draft"] and status["prerelease"] != preview:
        raise SystemExit("That version is already published on a different channel")

    assets = {asset["name"]: asset for asset in status["assets"]}
    for file in files:
        existing = assets.get(file.name)
        if existing and existing.get("digest") == "sha256:" + digest(file):
            continue
        if existing or not status["draft"]:
            raise SystemExit(f"Existing release assets do not match the build: {file.name}")
        assets[file.name] = upload_asset(status["id"], file)

    if any(assets.get(file.name, {}).get("digest") != "sha256:" + digest(file) for file in files):
        raise SystemExit("GitHub asset checksums do not match the package run")
    if status["draft"]:
        status = json.loads(gh("api", f"repos/{REPO}/releases/{status['id']}", "--method", "PATCH",
                               "-F", "draft=false", "-F", f"prerelease={str(preview).lower()}",
                               "-f", f"make_latest={str(not preview).lower()}", capture=True))
    write_cask(version, assets[MAC_PACKAGE])
    write_update_feed(status, assets)


if __name__ == "__main__":
    if sys.argv[1:] == ["--sync-feed"]:
        sync_update_feed()
    else:
        main()
