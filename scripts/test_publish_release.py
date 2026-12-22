"""Exercise artifact promotion offline, without GitHub credentials."""
import os
from pathlib import Path
import plistlib
import tempfile
import unittest
from zipfile import ZipFile

import publish_release as publish


class PackageTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.addCleanup(os.chdir, Path.cwd())
        os.chdir(temp.name)
        self.files = {}
        revision = "a" * 40
        for target, names in publish.PACKAGES.items():
            artifact = Path("artifacts", f"open-remote-{target}-{revision[:12]}")
            artifact.mkdir(parents=True)
            (artifact / "SOURCE_COMMIT.txt").write_text(revision + "\n")
            for name in names:
                self.files[name] = artifact / name
                (artifact / name).write_bytes(b"fixture")
        with ZipFile(self.files[publish.MAC_PACKAGE], "w") as z:
            z.writestr("OpenRemote.app/Contents/Info.plist",
                       plistlib.dumps({"CFBundleShortVersionString": "1.0.0"}))
        self.archive("open-remote-windows-x64.zip", "OpenRemoteDesktopHelper.exe", "open-remote.exe",
                     "ffmpeg/avcodec-62.dll", "ffmpeg/avutil-60.dll", "ffmpeg/licenses/COPYING.LGPLv2.1")
        self.archive("open-remote-ios-unsigned.ipa", "Payload/Runner.app/Runner")
        self.archive("open-remote-android-preview.apk", "lib/arm64-v8a/libopenremote_viewer_core.so",
                     "lib/x86_64/libopenremote_viewer_core.so")
        self.archive("open-remote-ffmpeg-source.zip", "COPYING.LGPLv2.1", "ffmpeg-8.1.4.tar.xz",
                     "scripts/windows-ffmpeg.patch")

    def archive(self, name, *members):
        with ZipFile(self.files[name], "w") as z:
            for member in members:
                z.writestr(member, b"fixture")

    def test_complete_release(self):
        files = publish.collect_packages("1.0.0")
        self.assertEqual({p.name for p in files}, set(self.files) | {"SHA256SUMS.txt", "SOURCE_COMMIT.txt"})
        self.assertTrue({"OpenRemote-Setup-x64.exe", "open-remote-linux-x64.deb",
                         "open-remote-macos-arm64.dmg"}.issubset(self.files))
        sums = Path("publish-dist/SHA256SUMS.txt").read_text()
        for name, src in self.files.items():
            self.assertIn(f"{publish.digest(src)}  {name}\n", sums)

    def test_missing_ffmpeg_source(self):
        self.files["open-remote-ffmpeg-source.zip"].unlink()
        with self.assertRaisesRegex(SystemExit, "ffmpeg-source"):
            publish.collect_packages("1.0.0")

    def test_mixed_revisions(self):
        self.files[publish.MAC_PACKAGE].with_name("SOURCE_COMMIT.txt").write_text("a" * 12 + "b" * 28)
        with self.assertRaisesRegex(SystemExit, "different source"):
            publish.collect_packages("1.0.0")

    def test_missing_android_abi(self):
        self.archive("open-remote-android-preview.apk", "lib/arm64-v8a/libopenremote_viewer_core.so")
        with self.assertRaisesRegex(KeyError, "x86_64"):
            publish.collect_packages("1.0.0")

    def test_missing_windows_helper(self):
        self.archive("open-remote-windows-x64.zip", "OpenRemote.exe")
        with self.assertRaisesRegex(KeyError, "OpenRemoteDesktopHelper.exe"):
            publish.collect_packages("1.0.0")


if __name__ == "__main__":
    unittest.main()
