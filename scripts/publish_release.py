"""Promote a successful OpenRemote build and refresh its Homebrew cask."""

import base64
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
import tempfile
import time
from urllib.parse import urlencode
from zipfile import ZipFile

from release_source import SHA, TAG, resolve


PACKAGES = {
    "windows-x64": ("open-remote-windows-x64.zip", "open-remote-windows-x64-setup.exe"),
    "macos-arm64": ("open-remote-macos-arm64.zip", "open-remote-macos-arm64.dmg"),
    "linux-x64": ("open-remote-linux-x64.deb", "open-remote-ffmpeg-source.zip"),
    "android-preview": ("open-remote-android.apk",),
    "ios-unsigned-preview": ("open-remote-ios.ipa",),
    "web-and-linux-server": (
        "open-remote-web.tar.gz",
        "open-remote-server-linux-amd64.tar.gz",
        "open-remote-server-linux-arm64.tar.gz",
    ),
}
MAC_PACKAGE = PACKAGES["macos-arm64"][0]
# Clients through 0.3.0 only look for this APK name. New releases no longer
# upload the duplicate file; sync_update_feed retains the newest release that
# carries it (v0.4.1) as a two-step upgrade bridge.
LEGACY_ANDROID_PACKAGE = "open-remote-android-preview.apk"
CASK = Path("Casks/open-remote.rb")
UPDATE_FEED = Path(".github/update-feed.json")
# Apps from 0.4.0 on read this one. The plain feed stays for older ones.
SIGNED_FEED = Path(".github/update-feed.signed.json")
REPO = "pepedd864/open-remote-releases"
CNB_REPO = "openremote-app/open-remote-release"
# In order of preference. Apps move on when one fails or is slow.
DOWNLOAD_SOURCES = [
    f"https://cnb.cool/{CNB_REPO}/-/releases/download/{{tag}}/{{asset}}",
    f"https://github.com/{REPO}/releases/download/{{tag}}/{{asset}}",
]
MIRROR_DOWNLOADS = (
    ("Windows 安装程序", "open-remote-windows-x64-setup.exe"),
    ("Windows 免安装", "open-remote-windows-x64.zip"),
    ("Mac", "open-remote-macos-arm64.dmg"),
    ("Linux", "open-remote-linux-x64.deb"),
    ("Android", "open-remote-android.apk"),
    ("iOS（未签名）", "open-remote-ios.ipa"),
)
MIRROR_LINKS = re.compile(r"<!-- cnb -->.*?<!-- /cnb -->\s*", re.S)
RELEASE_PAGES = [f"https://cnb.cool/{CNB_REPO}/-/releases/tag/{{tag}}"]
VERSION = r"(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)"


def gh(*args, capture=False):
    return subprocess.check_output(["gh", *args], text=True) if capture else subprocess.check_call(["gh", *args])


def digest(path):
    with path.open("rb") as file:
        return hashlib.file_digest(file, "sha256").hexdigest()


def check_apple_version(archive, path, source):
    info = plistlib.loads(archive.read(path))
    if (info.get("CFBundleShortVersionString") != source.app_version
            or str(info.get("CFBundleVersion")) != source.build_number):
        raise SystemExit(f"Apple app version or build number does not match {source.version}: {path}")


def collect_packages(source):
    dist = Path("publish-dist")
    dist.mkdir()
    markers = {"SOURCE_COMMIT.txt": source.commit, "SOURCE_TAG.txt": source.tag,
               "SOURCE_VERSION.txt": source.version}
    for target, filenames in PACKAGES.items():
        matches = list(Path("artifacts").glob(f"open-remote-{target}-*"))
        if len(matches) != 1:
            raise SystemExit(f"Expected exactly one artifact for {target}")
        artifact = matches[0]
        if artifact.is_symlink() or artifact.name != f"open-remote-{target}-{source.commit[:12]}":
            raise SystemExit(f"Artifact does not match the source tag: {artifact.name}")
        for name, expected in markers.items():
            marker = artifact / name
            if not marker.is_file() or marker.is_symlink() or marker.read_text().strip() != expected:
                raise SystemExit(f"{target}: {name} must match {source.tag} ({source.commit})")
        for filename in filenames:
            src = artifact / filename
            if not src.is_file() or src.is_symlink() or not src.stat().st_size:
                raise SystemExit(f"Missing or empty release file: {filename}")
            shutil.copyfile(src, dist / filename)

    with ZipFile(dist / "open-remote-windows-x64.zip") as archive:
        for path in ("OpenRemoteDesktopHelper.exe", "open-remote.exe", "ffmpeg/avcodec-62.dll",
                     "ffmpeg/avutil-60.dll", "ffmpeg/licenses/COPYING.LGPLv2.1"):
            archive.getinfo(path)
    (android,) = PACKAGES["android-preview"]
    with ZipFile(dist / android) as archive:
        archive.getinfo("lib/arm64-v8a/libopenremote_viewer_core.so")
        for path in archive.namelist():
            if path.startswith("lib/") and not path.startswith("lib/arm64-v8a/"):
                raise SystemExit(f"Unexpected Android ABI: {path}")
    with ZipFile(dist / "open-remote-ios.ipa") as archive:
        archive.getinfo("Payload/Runner.app/Runner")
        check_apple_version(archive, "Payload/Runner.app/Info.plist", source)
    with ZipFile(dist / "open-remote-ffmpeg-source.zip") as archive:
        archive.getinfo("COPYING.LGPLv2.1")
        archive.getinfo("scripts/windows-ffmpeg.patch")
        if not any(re.fullmatch(r"ffmpeg-[0-9.]+\.tar\.xz", f) for f in archive.namelist()):
            raise SystemExit("Missing FFmpeg source tarball")
    with ZipFile(dist / MAC_PACKAGE) as archive:
        check_apple_version(archive, "OpenRemote.app/Contents/Info.plist", source)

    (dist / "SOURCE_COMMIT.txt").write_text(source.commit + "\n")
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


def add_mirror_links(body, tag):
    """Direct CNB links for the release page. The feed drops them: the app
    shows notes as plain text and picks a source by itself."""
    if MIRROR_LINKS.search(body):
        return body
    links = " · ".join(f"[{label}](https://cnb.cool/{CNB_REPO}/-/releases/download/{tag}/{name})"
                       for label, name in MIRROR_DOWNLOADS)
    return f"<!-- cnb -->\n**国内下载（CNB）**：{links}\n<!-- /cnb -->\n\n{body}"


def feed_entry(release, assets):
    return {
        "tag_name": release["tag_name"],
        "prerelease": release["prerelease"],
        "body": MIRROR_LINKS.sub("", release.get("body") or ""),
        "assets": [{"name": asset["name"], "sha256": (asset.get("digest") or "").removeprefix("sha256:")}
                   for asset in sorted(assets, key=lambda asset: asset["name"])],
    }


def write_update_feed(release, assets):
    previous = json.loads(UPDATE_FEED.read_text()) if UPDATE_FEED.exists() else []
    entries = [entry for entry in previous if entry["prerelease"] != release["prerelease"]]
    entries.append(feed_entry(release, assets.values()))
    save_update_feed(entries)


def save_update_feed(entries):
    entries.sort(key=lambda entry: entry["prerelease"])
    UPDATE_FEED.write_text(json.dumps(entries, ensure_ascii=False, indent=2) + "\n")


def sign_update_feed(key):
    """Write the feed current apps read. Mirrors may carry it: the signature
    covers the checksums and the addresses."""
    payload = json.dumps({
        "serial": int(time.time()),
        "sources": DOWNLOAD_SOURCES,
        "pages": RELEASE_PAGES,
        "releases": json.loads(UPDATE_FEED.read_text()),
    }, ensure_ascii=False)
    with tempfile.TemporaryDirectory() as folder:
        message = Path(folder, "payload")
        message.write_text(payload)
        signature = subprocess.check_output(
            ["openssl", "pkeyutl", "-sign", "-rawin", "-inkey", key, "-in", message])
    SIGNED_FEED.write_text(json.dumps({
        "payload": payload,
        "signature": base64.b64encode(signature).decode(),
    }, ensure_ascii=False, indent=2) + "\n")


def sync_update_feed(published_tag=None):
    # Keep, for every installable package, the newest release that carries it,
    # so an Android-only release does not hide the latest desktop build (and
    # vice versa). Clients skip entries without their own package.
    feed_packages = (
        PACKAGES["macos-arm64"][0],
        PACKAGES["windows-x64"][0],
        *PACKAGES["android-preview"],
        LEGACY_ANDROID_PACKAGE,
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
                current[key] = (number, release, release["assets"])
    entries = {}
    for number, release, assets in current.values():
        entries[(release["prerelease"], number)] = feed_entry(release, assets)
    if published_tag:
        # The GitHub releases list can lag behind publication. Don't sign an
        # older snapshot or a partially indexed set of downloads on a retry.
        expected = next((entry for entry in json.loads(UPDATE_FEED.read_text())
                         if not entry["prerelease"] and entry["tag_name"] == published_tag), None)
        if not expected or not any(entry["tag_name"] == published_tag and not entry["prerelease"]
                                   and entry["assets"] == expected["assets"] for entry in entries.values()):
            raise SystemExit(f"Release list does not match the published packages for {published_tag}. Retry sync.")
    save_update_feed([entries[key] for key in sorted(entries, reverse=True)])


def check_release_tag(tag, package_commit):
    # GitHub ignores target_commitish if the release repository tag already exists.
    ref = f"refs/tags/{tag}"
    peeled = ref + "^{}"
    lines = subprocess.check_output(["git", "ls-remote", "--tags", "origin", ref, peeled], text=True)
    refs = {name: sha for sha, name in (line.split() for line in lines.splitlines())}
    if refs and refs.get(peeled, refs.get(ref)) != package_commit:
        raise SystemExit("The release tag already points to a different packaging commit")


def main():
    version = os.environ["RELEASE_VERSION"]
    if os.environ["RELEASE_PREVIEW"] not in ("true", "false"):
        raise SystemExit("Select a release channel")
    preview = os.environ["RELEASE_PREVIEW"] == "true"
    tag = "v" + version
    match = TAG.fullmatch(tag)
    if not match or preview != (version != match[1]):
        raise SystemExit("Use preview only for X.Y.Z-beta.N or X.Y.Z-rc.N. Stable releases use X.Y.Z.")
    package_commit = os.environ["PACKAGE_COMMIT"]
    if not SHA.fullmatch(package_commit):
        raise SystemExit("Expected the release repository commit used for packaging")
    source = resolve("source", tag=tag)
    if not preview and CASK.exists():
        prior = re.search(r'^  version "([0-9.]+)"$', CASK.read_text(), re.MULTILINE)
        if prior and tuple(map(int, version.split("."))) < tuple(map(int, prior[1].split("."))):
            raise SystemExit("The cask already points to a newer version")

    files = collect_packages(source)
    check_release_tag(tag, package_commit)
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
                              "-f", f"target_commitish={package_commit}",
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
        body = (status.get("body") or "").strip()
        attribution = f"[对应源码 {tag}]({source.url}) · `{source.commit}`"
        if attribution not in body:
            body = f"{body}\n\n{attribution}".strip()
        if not preview:
            body = add_mirror_links(body, tag)
        status = json.loads(gh("api", f"repos/{REPO}/releases/{status['id']}", "--method", "PATCH",
                               "-f", f"target_commitish={package_commit}", "-f", f"body={body}",
                               "-F", "draft=false", "-F", f"prerelease={str(preview).lower()}",
                               "-f", f"make_latest={str(not preview).lower()}", capture=True))
    # Installed clients recognize only numeric tags. Previews are GitHub downloads.
    if not preview:
        write_cask(version, assets[MAC_PACKAGE])
        write_update_feed(status, assets)


if __name__ == "__main__":
    if sys.argv[1:] == ["--sync-feed"]:
        sync_update_feed(os.environ.get("PUBLISHED_TAG"))
    elif sys.argv[1:2] == ["--sign-feed"] and len(sys.argv) == 3:
        sign_update_feed(sys.argv[2])
    else:
        main()
