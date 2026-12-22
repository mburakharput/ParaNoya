"""Two different EXE names for one signed version; never call an installer."""
import hashlib
import io
import json
import unittest
from unittest.mock import patch
from urllib.parse import quote
from nacl.signing import SigningKey
from src.updates.central_updates import check, UpdateError
from src.updates.verified_download import download_verified
from src.updates.signed_release import SignatureError, safe_installer_name

class ManifestSelectedInstallerTests(unittest.TestCase):
    VERSION = "2.0.0"
    BASE = "https://github.com/mburakharput/uygulama-guncellemeleri/releases/download/ParaNoya-v2.0.0/"
    NAMES = ("ParaNoya-2.0.0-Windows-x64-Setup.exe", "ParaNoya Custom Installer.exe")

    def make_case(self, name, *, signature_bad=False, duplicate=False, signed_digest=None):
        signer = SigningKey(bytes(range(32)))  # synthetic test key, never a publisher key
        payload = b"synthetic setup payload - never executed"
        digest = signed_digest or hashlib.sha256(payload).hexdigest()
        record = {"schema": 1, "app": "ParaNoya", "version": self.VERSION,
                  "tag": "ParaNoya-v2.0.0", "name": name, "size": len(payload), "sha256": digest}
        raw = json.dumps(record, separators=(",", ":")).encode("ascii")
        signature = signer.sign(raw).signature.hex().encode("ascii")
        if signature_bad:
            signature = b"00" * 64
        manifest_name = "ParaNoya-2.0.0-manifest.json"
        assets = [
            {"name": name, "state": "uploaded", "browser_download_url": self.BASE + quote(name, safe=""),
             "digest": "sha256:" + digest, "size": len(payload)},
            {"name": manifest_name, "state": "uploaded", "browser_download_url": self.BASE + manifest_name},
            {"name": manifest_name + ".sig", "state": "uploaded", "browser_download_url": self.BASE + manifest_name + ".sig"},
        ]
        if duplicate:
            assets.insert(1, dict(assets[0]))
        releases = [{"tag_name": "ParaNoya-v2.0.0", "assets": assets}]
        config = {"repository": "mburakharput/uygulama-guncellemeleri", "asset_prefix": "ParaNoya",
                  "tag_prefix": "ParaNoya-v", "version": "1.0.0", "updates_enabled": True,
                  "signing_public_key": signer.verify_key.encode().hex()}
        return config, payload, raw, signature, releases

    def run_case(self, name, **options):
        config, payload, raw, signature, releases = self.make_case(name, **options)
        with patch("src.updates.central_updates.urlopen", return_value=io.BytesIO(json.dumps(releases).encode())), \
             patch("src.updates.central_updates._read_small", side_effect=lambda u: signature if u.endswith(".sig") else raw), \
             patch("src.updates.verified_download._open", return_value=io.BytesIO(payload)) as opener:
            return config, payload, check(config), opener

    def test_two_valid_executable_names_for_same_version(self):
        for name in self.NAMES:
            with self.subTest(name=name):
                config, payload, raw, signature, releases = self.make_case(name)
                with patch("src.updates.central_updates.urlopen", return_value=io.BytesIO(json.dumps(releases).encode())), \
                     patch("src.updates.central_updates._read_small", side_effect=lambda u: signature if u.endswith(".sig") else raw), \
                     patch("src.updates.verified_download._open", return_value=io.BytesIO(payload)) as opener:
                    item = check(config)
                    self.assertEqual(item["name"], name)
                    self.assertEqual(item["url"], self.BASE + quote(name, safe=""))
                    file = download_verified(config, item)
                    try:
                        self.assertEqual(file.name, name)
                        self.assertEqual(file.read_bytes(), payload)
                        opener.assert_called_once_with(self.BASE + quote(name, safe=""))
                    finally:
                        file.unlink(); file.parent.rmdir()

    def test_invalid_signature_rejected_before_download(self):
        config, payload, raw, signature, releases = self.make_case(self.NAMES[1], signature_bad=True)
        with patch("src.updates.central_updates.urlopen", return_value=io.BytesIO(json.dumps(releases).encode())), \
             patch("src.updates.central_updates._read_small", side_effect=lambda u: signature if u.endswith(".sig") else raw), \
             patch("src.updates.verified_download._open") as opener:
            with self.assertRaises(UpdateError):check(config)
            opener.assert_not_called()

    def test_wrong_sha256_rejected_before_install(self):
        config, payload, raw, signature, releases = self.make_case(self.NAMES[1], signed_digest="1" * 64)
        with patch("src.updates.central_updates.urlopen", return_value=io.BytesIO(json.dumps(releases).encode())), \
             patch("src.updates.central_updates._read_small", side_effect=lambda u: signature if u.endswith(".sig") else raw), \
             patch("src.updates.verified_download._open", return_value=io.BytesIO(payload)):
            item = check(config)
            with self.assertRaises(UpdateError):download_verified(config, item)

    def test_path_in_signed_name_rejected(self):
        for name in ("../Setup.exe", "folder/Setup.exe", r"folder\Setup.exe", "https://example.com/Setup.exe"):
            with self.subTest(name=name):
                config, payload, raw, signature, releases = self.make_case(name)
                with patch("src.updates.central_updates.urlopen", return_value=io.BytesIO(json.dumps(releases).encode())), \
                     patch("src.updates.central_updates._read_small", side_effect=lambda u: signature if u.endswith(".sig") else raw):
                    with self.assertRaises(UpdateError):check(config)

    def test_duplicate_release_asset_rejected(self):
        config, payload, raw, signature, releases = self.make_case(self.NAMES[0], duplicate=True)
        with patch("src.updates.central_updates.urlopen", return_value=io.BytesIO(json.dumps(releases).encode())), \
             patch("src.updates.central_updates._read_small", side_effect=lambda u: signature if u.endswith(".sig") else raw):
            with self.assertRaises(UpdateError):check(config)

if __name__ == "__main__":
    unittest.main()
