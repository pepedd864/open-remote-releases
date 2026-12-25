"""Exercise artifact promotion offline, without GitHub credentials."""
import base64
import os
from pathlib import Path
import plistlib
import shutil
import subprocess
import tempfile
import unittest
from unittest.mock import patch
import json
from zipfile import ZipFile

import publish_release as publish
from release_source import Source


class PackageTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.addCleanup(os.chdir, Path.cwd())
        os.chdir(temp.name)
        self.files = {}
        revision = "a" * 40
        self.source = Source(revision, "v1.0.0", "1.0.0+42")
        for target, names in publish.PACKAGES.items():
            artifact = Path("artifacts", f"open-remote-{target}-{revision[:12]}")
            artifact.mkdir(parents=True)
            (artifact / "SOURCE_COMMIT.txt").write_text(revision + "\n")
            (artifact / "SOURCE_VERSION.txt").write_text(self.source.version + "\n")
            (artifact / "SOURCE_TAG.txt").write_text(self.source.tag + "\n")
            for name in names:
                self.files[name] = artifact / name
                (artifact / name).write_bytes(b"fixture")
        self.apple_packages()
        self.archive("open-remote-windows-x64.zip", "OpenRemoteDesktopHelper.exe", "open-remote.exe",
                     "ffmpeg/avcodec-62.dll", "ffmpeg/avutil-60.dll", "ffmpeg/licenses/COPYING.LGPLv2.1")
        self.archive("open-remote-android.apk", "lib/arm64-v8a/libopenremote_viewer_core.so")
        self.archive("open-remote-ffmpeg-source.zip", "COPYING.LGPLv2.1", "ffmpeg-8.1.4.tar.xz",
                     "scripts/windows-ffmpeg.patch")

    def apple_packages(self, mac_build="42", ios_version="1.0.0"):
        with ZipFile(self.files[publish.MAC_PACKAGE], "w") as z:
            z.writestr("OpenRemote.app/Contents/Info.plist",
                       plistlib.dumps({"CFBundleShortVersionString": "1.0.0", "CFBundleVersion": mac_build}))
        with ZipFile(self.files["open-remote-ios.ipa"], "w") as z:
            z.writestr("Payload/Runner.app/Runner", b"fixture")
            z.writestr("Payload/Runner.app/Info.plist",
                       plistlib.dumps({"CFBundleShortVersionString": ios_version, "CFBundleVersion": "42"}))

    def archive(self, name, *members):
        with ZipFile(self.files[name], "w") as z:
            for member in members:
                z.writestr(member, b"fixture")

    def test_android_feed(self):
        old, new = publish.LEGACY_ANDROID_PACKAGE, "open-remote-android.apk"
        releases = [dict(tag_name=f"v1.0.{i}", draft=False, prerelease=False,
                         assets=[{"name": name} for name in names])
                    for i, names in enumerate([[old], [new], [old, new], [new]])]
        publish.UPDATE_FEED.parent.mkdir()
        for count, expected in [(1, [0]), (2, [1, 0]), (3, [2]), (4, [3, 2])]:
            with patch.object(publish, "list_releases", return_value=releases[:count]):
                publish.sync_update_feed()
            entries = json.loads(publish.UPDATE_FEED.read_text())
            self.assertEqual([e["tag_name"] for e in entries], [f"v1.0.{i}" for i in expected])
        # Verify published_tag check succeeds when a new release drops the legacy APK
        # and keeps the previous release as a stepping stone.
        publish.save_update_feed([publish.feed_entry(releases[3], releases[3]["assets"])])
        with patch.object(publish, "list_releases", return_value=releases):
            publish.sync_update_feed("v1.0.3")
        entries = json.loads(publish.UPDATE_FEED.read_text())
        self.assertEqual([e["tag_name"] for e in entries], ["v1.0.3", "v1.0.2"])

    def test_stable_publish_waits_for_the_exact_packages(self):
        publish.UPDATE_FEED.parent.mkdir()
        release = dict(tag_name="v1.0.1", draft=False, prerelease=False, body="original",
                       assets=[{"name": publish.MAC_PACKAGE, "digest": "sha256:" + "a" * 64},
                               {"name": "SHA256SUMS.txt", "digest": "sha256:" + "b" * 64}])
        publish.save_update_feed([publish.feed_entry(release, release["assets"])])
        expected = publish.UPDATE_FEED.read_bytes()
        for stale in [dict(release, tag_name="v1.0.0"), dict(release, prerelease=True),
                      dict(release, assets=release["assets"][:1])]:
            with patch.object(publish, "list_releases", return_value=[stale]), self.assertRaisesRegex(SystemExit, "v1.0.1"):
                publish.sync_update_feed("v1.0.1")
            self.assertEqual(publish.UPDATE_FEED.read_bytes(), expected)
        with patch.object(publish, "list_releases", return_value=[dict(release, body="edited")]):
            publish.sync_update_feed("v1.0.1")
        self.assertEqual(json.loads(publish.UPDATE_FEED.read_text())[0]["body"], "edited")

    @unittest.skipUnless(shutil.which("openssl"), "needs openssl")
    def test_mirror_links_stay_out_of_the_feed(self):
        body = publish.add_mirror_links("更新内容", "v1.2.3")
        self.assertIn("/-/releases/download/v1.2.3/open-remote-android.apk", body)
        self.assertEqual(publish.add_mirror_links(body, "v1.2.3"), body)
        release = {"tag_name": "v1.2.3", "prerelease": False, "body": body.replace("\n", "\r\n")}
        self.assertEqual(publish.feed_entry(release, [])["body"], "更新内容")
        packaged = {name for names in publish.PACKAGES.values() for name in names}
        self.assertLessEqual({name for _, name in publish.MIRROR_DOWNLOADS}, packaged)

    def test_signed_feed(self):
        publish.UPDATE_FEED.parent.mkdir()
        release = dict(tag_name="v1.0.0", draft=False, prerelease=False,
                       assets=[{"name": publish.MAC_PACKAGE, "digest": "sha256:" + "a" * 64}])
        with patch.object(publish, "list_releases", return_value=[release]):
            publish.sync_update_feed()
        subprocess.check_call(["openssl", "genpkey", "-algorithm", "ed25519", "-out", "key.pem"])
        publish.sign_update_feed("key.pem")
        feed = json.loads(publish.SIGNED_FEED.read_text())
        self.assertEqual(json.loads(feed["payload"])["releases"][0]["assets"],
                         [{"name": publish.MAC_PACKAGE, "sha256": "a" * 64}])
        Path("payload").write_text(feed["payload"])
        Path("signature").write_bytes(base64.b64decode(feed["signature"]))
        subprocess.check_call(["openssl", "pkeyutl", "-verify", "-rawin", "-inkey", "key.pem",
                               "-in", "payload", "-sigfile", "signature"], stdout=subprocess.DEVNULL)

    def test_complete_release(self):
        files = publish.collect_packages(self.source)
        self.assertEqual({p.name for p in files}, set(self.files) | {"SHA256SUMS.txt", "SOURCE_COMMIT.txt"})
        self.assertTrue({"open-remote-windows-x64-setup.exe", "open-remote-linux-x64.deb",
                         "open-remote-macos-arm64.dmg"}.issubset(self.files))
        sums = Path("publish-dist/SHA256SUMS.txt").read_text()
        for name, src in self.files.items():
            self.assertIn(f"{publish.digest(src)}  {name}\n", sums)

    def test_missing_ffmpeg_source(self):
        self.files["open-remote-ffmpeg-source.zip"].unlink()
        with self.assertRaisesRegex(SystemExit, "ffmpeg-source"):
            publish.collect_packages(self.source)

    def test_mixed_revisions(self):
        self.files[publish.MAC_PACKAGE].with_name("SOURCE_COMMIT.txt").write_text("a" * 12 + "b" * 28)
        with self.assertRaisesRegex(SystemExit, "SOURCE_COMMIT"):
            publish.collect_packages(self.source)

    def test_reject_matching_packages_from_another_commit(self):
        for marker in Path("artifacts").glob("*/SOURCE_COMMIT.txt"):
            marker.write_text("a" * 12 + "b" * 28)
        with self.assertRaisesRegex(SystemExit, "SOURCE_COMMIT"):
            publish.collect_packages(self.source)

    def test_missing_tag(self):
        self.files[publish.MAC_PACKAGE].with_name("SOURCE_TAG.txt").unlink()
        with self.assertRaisesRegex(SystemExit, "SOURCE_TAG"):
            publish.collect_packages(self.source)

    def test_rc_cannot_be_promoted_as_stable(self):
        self.files[publish.MAC_PACKAGE].with_name("SOURCE_TAG.txt").write_text("v1.0.0-rc.1")
        with self.assertRaisesRegex(SystemExit, "SOURCE_TAG"):
            publish.collect_packages(self.source)

    def test_wrong_build_number(self):
        self.files["open-remote-android.apk"].with_name("SOURCE_VERSION.txt").write_text("1.0.0+41")
        with self.assertRaisesRegex(SystemExit, "SOURCE_VERSION"):
            publish.collect_packages(self.source)

    def test_offline_build(self):
        folder = self.files[publish.MAC_PACKAGE].parent
        folder.rename(folder.with_name(folder.name.replace("open-remote-", "offline-")))
        with self.assertRaisesRegex(SystemExit, "exactly one artifact"):
            publish.collect_packages(self.source)

    def test_wrong_mac_build(self):
        self.apple_packages(mac_build="41")
        with self.assertRaisesRegex(SystemExit, "OpenRemote.app"):
            publish.collect_packages(self.source)

    def test_wrong_ios_version(self):
        self.apple_packages(ios_version="1.1.0")
        with self.assertRaisesRegex(SystemExit, "Runner.app"):
            publish.collect_packages(self.source)

    def test_missing_android_core(self):
        self.archive("open-remote-android.apk", "lib/arm64-v8a/libapp.so")
        with self.assertRaisesRegex(KeyError, "libopenremote_viewer_core"):
            publish.collect_packages(self.source)

    def test_unexpected_android_dependency(self):
        self.archive("open-remote-android.apk", "lib/arm64-v8a/libopenremote_viewer_core.so",
                     "lib/x86_64/libother.so")
        with self.assertRaisesRegex(SystemExit, "Unexpected Android ABI"):
            publish.collect_packages(self.source)

    def test_missing_windows_helper(self):
        self.archive("open-remote-windows-x64.zip", "OpenRemote.exe")
        with self.assertRaisesRegex(KeyError, "OpenRemoteDesktopHelper.exe"):
            publish.collect_packages(self.source)


    def test_release_tag_cannot_be_reused_for_another_build(self):
        ref = "refs/tags/v1.0.0"
        commit = "f" * 40
        with patch.object(publish.subprocess, "check_output") as query:
            for records in ("", f"{commit}\t{ref}\n", f"{'1' * 40}\t{ref}\n{commit}\t{ref}^{{}}\n"):
                query.return_value = records
                publish.check_release_tag("v1.0.0", commit)
            query.return_value = f"{'2' * 40}\t{ref}\n"
            with self.assertRaisesRegex(SystemExit, "packaging commit"):
                publish.check_release_tag("v1.0.0", commit)

    def test_wrong_channel(self):
        for version, preview in [("1.0.0", "true"), ("1.0.0-beta.1", "false"), ("v1.0.0", "false")]:
            with patch.dict(os.environ, RELEASE_VERSION=version, RELEASE_PREVIEW=preview):
                with self.assertRaisesRegex(SystemExit, "preview"):
                    publish.main()

    def simulate_publish(self, tag, preview):
        source = Source(self.source.commit, tag, self.source.version)
        for marker in Path("artifacts").glob("*/SOURCE_TAG.txt"):
            marker.write_text(tag)
        package_commit = "f" * 40
        draft = dict(tag_name=tag, draft=True, id=5, assets=[], body="Release notes")
        published = dict(tag_name=tag, draft=False, prerelease=preview)
        with (
            patch.dict(os.environ, RELEASE_VERSION=tag[1:], RELEASE_PREVIEW=str(preview).lower(),
                       PACKAGE_COMMIT=package_commit, RELEASE_DRAFT_ID="", RELEASE_NOTES=draft["body"]),
            patch.object(publish, "resolve", return_value=source) as resolve,
            patch.object(publish, "check_release_tag") as check,
            patch.object(publish, "find_release", return_value=None),
            patch.object(publish, "gh", side_effect=[json.dumps(draft), json.dumps(published)]) as api,
            patch.object(publish, "upload_asset", side_effect=lambda _, f: {"digest": "sha256:" + publish.digest(f)}),
            patch.object(publish, "write_cask") as cask,
            patch.object(publish, "write_update_feed") as feed,
        ):
            publish.main()
        resolve.assert_called_once_with("source", tag=tag)
        check.assert_called_once_with(tag, package_commit)
        create, promote = api.call_args_list
        for call in (create, promote):
            self.assertIn(f"target_commitish={package_commit}", call.args)
        body = next(arg for arg in promote.args if arg.startswith("body="))
        self.assertIn(draft["body"], body)
        self.assertIn(source.url, body)
        self.assertIn(source.commit, body)
        self.assertIn(f"make_latest={str(not preview).lower()}", promote.args)
        self.assertIn(f"prerelease={str(preview).lower()}", promote.args)
        self.assertEqual(cask.call_count, int(not preview))
        self.assertEqual(feed.call_count, int(not preview))

    def test_stable_release(self):
        self.simulate_publish("v1.0.0", False)

    def test_preview_keeps_stable_feed_and_cask(self):
        self.simulate_publish("v1.0.0-beta.1", True)


if __name__ == "__main__":
    unittest.main()
