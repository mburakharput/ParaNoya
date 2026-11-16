"""No network, publisher key or installer execution; synthetic Ed25519 fixtures."""
import hashlib
import io
import json
import unittest
from unittest.mock import patch
from urllib.parse import quote
from nacl.signing import SigningKey
from central_updates import check, UpdateError
from verified_download import download_verified


class ManifestSelectedInstallerTests(unittest.TestCase):
    BASE = "https://github.com/mburakharput/uygulama-guncellemeleri/releases/download/ParaNoya-v2.0.0/"
    NAMES = ("ParaNoya-2.0.0-Windows-x64-Setup.exe", "ParaNoya Custom Installer.exe")

    def fixture(self, name, *, broken_signature=False, duplicate=False, signed_sha=None):
        signer = SigningKey(bytes(range(32)))
        payload = b"synthetic setup fixture; never execute"
        digest = signed_sha or hashlib.sha256(payload).hexdigest()
        record = dict(schema=1, app="ParaNoya", version="2.0.0", tag="ParaNoya-v2.0.0",
                      name=name, size=len(payload), sha256=digest)
        raw = json.dumps(record, separators=(",", ":")).encode("ascii")
        sig = signer.sign(raw).signature.hex().encode("ascii")
        if broken_signature:
            sig = b"00" * 64
        manifest_name = "ParaNoya-2.0.0-manifest.json"
        exe_asset = dict(name=name, state="uploaded", browser_download_url=self.BASE + quote(name, safe=""),
                         digest="sha256:" + digest, size=len(payload))
        assets = [exe_asset,
                  dict(name=manifest_name, state="uploaded", browser_download_url=self.BASE + manifest_name),
                  dict(name=manifest_name + ".sig", state="uploaded", browser_download_url=self.BASE + manifest_name + ".sig")]
        if duplicate:
            assets.append(dict(exe_asset))
        releases = [dict(tag_name="ParaNoya-v2.0.0", assets=assets)]
        config = dict(repository="mburakharput/uygulama-guncellemeleri", tag_prefix="ParaNoya-v",
                      version="1.0.0", updates_enabled=True,
                      signing_public_key=signer.verify_key.encode().hex())
        return config, payload, raw, sig, releases

    def mocked(self, config, payload, raw, sig, releases):
        from contextlib import ExitStack
        stack = ExitStack()
        stack.enter_context(patch("central_updates.urlopen", return_value=io.BytesIO(json.dumps(releases).encode())))
        stack.enter_context(patch("central_updates._read_small", side_effect=lambda url: sig if url.endswith(".sig") else raw))
        opener = stack.enter_context(patch("verified_download._open", return_value=io.BytesIO(payload)))
        return stack, opener

    def test_same_version_accepts_two_signed_exe_names(self):
        for name in self.NAMES:
            with self.subTest(name=name):
                values = self.fixture(name)
                stack, opener = self.mocked(*values)
                with stack:
                    item = check(values[0])
                    self.assertEqual(item["name"], name)
                    path = download_verified(values[0], item)
                    try:
                        self.assertEqual(path.name, name)
                        self.assertEqual(path.read_bytes(), values[1])
                        opener.assert_called_once_with(self.BASE + quote(name, safe=""))
                    finally:
                        path.unlink()
                        path.parent.rmdir()

    def test_invalid_signature_rejected_before_download(self):
        values = self.fixture(self.NAMES[1], broken_signature=True)
        stack, opener = self.mocked(*values)
        with stack:
            with self.assertRaises(UpdateError):
                check(values[0])
            opener.assert_not_called()

    def test_wrong_sha256_rejected_after_download(self):
        values = self.fixture(self.NAMES[1], signed_sha="1" * 64)
        stack, _ = self.mocked(*values)
        with stack:
            item = check(values[0])
            with self.assertRaises(UpdateError):
                download_verified(values[0], item)

    def test_path_or_url_names_rejected(self):
        for name in ("../Setup.exe", "folder/Setup.exe", r"folder\\Setup.exe",
                     "https://example.com/Setup.exe"):
            with self.subTest(name=name):
                values = self.fixture(name)
                stack, _ = self.mocked(*values)
                with stack:
                    with self.assertRaises(UpdateError):
                        check(values[0])

    def test_multiple_matching_release_files_rejected(self):
        values = self.fixture(self.NAMES[0], duplicate=True)
        stack, _ = self.mocked(*values)
        with stack:
            with self.assertRaises(UpdateError):
                check(values[0])


if __name__ == "__main__":
    unittest.main()
