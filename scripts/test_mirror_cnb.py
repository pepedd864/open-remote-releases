"""Exercise the CNB mirror offline."""
import hashlib
import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import urllib.error

import mirror_cnb as cnb


class MirrorTest(unittest.TestCase):
    def setUp(self):
        self.sha = hashlib.sha256(b"package").hexdigest()
        self.entry = {"tag_name": "v1.0.0", "prerelease": False, "body": "notes",
                      "assets": [{"name": "a.zip", "sha256": self.sha}]}
        self.calls, self.puts, self.release = [], [], None
        for name, value in (("call", self.call), ("put", lambda url, file: self.puts.append((url, file.read_bytes())))):
            p = patch.object(cnb, name, value); p.start(); self.addCleanup(p.stop)
        p = patch.object(cnb.subprocess, "check_call", self.download); p.start(); self.addCleanup(p.stop)

    def download(self, args):
        Path(args[args.index("--dir") + 1], args[args.index("--pattern") + 1]).write_bytes(b"package")

    def call(self, method, url, body=None):
        self.calls.append((method, url, body))
        if method == "GET":
            if "?page=" in url:
                return getattr(self, "cnb_releases", [])
            if self.release is None:
                raise urllib.error.HTTPError(url, 404, "missing", {}, None)
            return self.release
        if method == "PATCH":
            return {"id": url.rsplit("/", 1)[-1], **(body or {})}
        if url == cnb.API:
            return {"id": "7", "assets": []}
        if url.endswith("asset-upload-url"):
            self.assertEqual((body["size"], body["ttl"]), (7, 0))
            return {"upload_url": "https://storage.example/x", "verify_url": "https://api.cnb.cool/verify"}

    def test_uploads_then_confirms(self):
        cnb.mirror(self.entry)
        self.assertEqual(self.puts, [("https://storage.example/x", b"package")])
        self.assertEqual(self.calls[-1][:2], ("POST", "https://api.cnb.cool/verify"))

    def test_skips_what_is_there(self):
        self.release = {"id": "7", "tag_name": "v1.0.0", "body": "notes",
                        "assets": [{"name": "a.zip", "size": 7, "hash_algo": "sha256", "hash_value": self.sha}]}
        cnb.mirror(self.entry)
        self.assertEqual(self.puts, [])
        self.assertFalse(any(m == "PATCH" for m, _, _ in self.calls))
        self.release["assets"][0]["hash_value"] = "0" * 64
        cnb.mirror(self.entry)
        self.assertEqual(len(self.puts), 1)

    def test_patches_changed_release_body_on_cnb(self):
        self.release = {"id": "7", "tag_name": "v1.0.0", "body": "old notes",
                        "assets": [{"name": "a.zip", "size": 7, "hash_algo": "sha256", "hash_value": self.sha}]}
        cnb.mirror(self.entry)
        patches = [(u, b) for m, u, b in self.calls if m == "PATCH"]
        self.assertEqual(patches, [(f"{cnb.API}/7", {"body": "notes"})])

    def test_sync_release_notes_updates_older_cnb_tags(self):
        self.cnb_releases = [
            {"id": "10", "tag_name": "v1.0.0", "body": "current"},
            {"id": "9", "tag_name": "v0.9.0", "body": "stale old"},
            {"id": "8", "tag_name": "v0.8.0", "body": "already fresh"},
        ]
        gh_releases = [
            {"tag_name": "v1.0.0", "draft": False, "body": "ignored because skipped"},
            {"tag_name": "v0.9.0", "draft": False, "body": "<!-- cnb -->\nlinks\n<!-- /cnb -->\n\nbilingual notes"},
            {"tag_name": "v0.8.0", "draft": False, "body": "already fresh"},
        ]
        with patch.object(cnb.publish, "list_releases", return_value=gh_releases):
            cnb.sync_release_notes(skip_tags={"v1.0.0"})
        patches = [(u, b) for m, u, b in self.calls if m == "PATCH"]
        self.assertEqual(patches, [(f"{cnb.API}/9", {"body": "bilingual notes"})])

    def test_refuses_a_package_unlike_the_feed(self):
        self.entry["assets"][0]["sha256"] = "0" * 64
        with self.assertRaisesRegex(SystemExit, "Checksum"):
            cnb.mirror(self.entry)
        self.assertEqual(self.puts, [])

    def test_feed_changes_only_after_successful_upload(self):
        with tempfile.TemporaryDirectory() as folder, patch.object(cnb, "push_feed") as push, \
                patch.object(cnb.publish, "SIGNED_FEED", Path(folder, "signed.json")), \
                patch.object(cnb.publish, "UPDATE_FEED", Path(folder, "feed.json")):
            signed = {"payload": json.dumps({"releases": [self.entry]})}
            cnb.publish.SIGNED_FEED.write_text(json.dumps(signed))
            cnb.publish.UPDATE_FEED.write_text("[]")
            with self.assertRaisesRegex(SystemExit, "different releases"):
                cnb.sync()
            self.assertEqual(self.calls, [])
            cnb.publish.UPDATE_FEED.write_text(json.dumps([self.entry]))
            with patch.object(cnb, "put", side_effect=SystemExit("interrupted")), self.assertRaisesRegex(SystemExit, "interrupted"):
                cnb.sync()
            push.assert_not_called()
            with patch.object(cnb.publish, "list_releases", return_value=[]):
                cnb.sync()
            self.assertIn(("POST", "https://api.cnb.cool/verify"), [(m, u) for m, u, _ in self.calls])
            push.assert_called_once_with()


class TokenTest(unittest.TestCase):
    def test_token_stays_with_the_api(self):
        with patch.dict(os.environ, CNB_TOKEN="secret"), self.assertRaises(SystemExit):
            cnb.call("POST", "https://api.cnb.cool.example/x")

    def test_feed_is_pushed_without_the_token_in_arguments(self):
        seen = []
        with tempfile.TemporaryDirectory() as folder, patch.dict(os.environ, CNB_TOKEN="secret"):
            feed = Path(folder, "update-feed.signed.json")
            feed.write_text(json.dumps({}))
            with patch.object(cnb.publish, "SIGNED_FEED", feed):
                cnb.push_feed(run=lambda args, env: seen.append(args))
        self.assertIn("push", seen[-1])
        self.assertNotIn("secret", json.dumps(seen))


if __name__ == "__main__":
    unittest.main()
