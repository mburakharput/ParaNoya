import unittest
from src.updates.central_updates import load_config, check, candidate, UpdateError

class CentralDiscoveryTests(unittest.TestCase):
    def setUp(self):
        self.config = {**load_config(),'version':'1.2.5.4','updates_enabled':False}

    def test_feature_disabled_and_no_network(self):
        self.assertIsNone(check(self.config))

    def test_no_unsigned_or_missing_installer(self):
        release = {"tag_name": "ParaNoya-v1.2.5.5", "assets": []}
        self.assertIsNone(candidate(self.config, release))

    def test_reject_old_version(self):
        self.assertIsNone(candidate(self.config, {"tag_name": "ParaNoya-v1.2.5.3"}))

    def test_bad_manifest_url_cannot_discover_release(self):
        release = {"tag_name": "ParaNoya-v1.2.5.5", "assets": [
            {"name": "ParaNoya-1.2.5.5-manifest.json", "state": "uploaded",
             "browser_download_url": "https://evil.example/manifest.json"}]}
        self.assertIsNone(candidate(self.config, release))

    def test_valid_metadata_is_not_an_install_authorization(self):
        release = {"tag_name": "ParaNoya-v1.2.5.5", "assets": [
            {"name": "ParaNoya-1.2.5.5-Windows-x64-Setup.exe", "state": "uploaded",
             "browser_download_url": "https://github.com/mburakharput/uygulama-guncellemeleri/releases/download/ParaNoya-v1.2.5.5/ParaNoya-1.2.5.5-Windows-x64-Setup.exe",
             "digest": "sha256:" + "a"*64, "size": 120},
            {"name": "ParaNoya-1.2.5.5-manifest.json", "state": "uploaded", "browser_download_url": "https://github.com/mburakharput/uygulama-guncellemeleri/releases/download/ParaNoya-v1.2.5.5/ParaNoya-1.2.5.5-manifest.json"},
            {"name": "ParaNoya-1.2.5.5-manifest.json.sig", "state": "uploaded", "browser_download_url": "https://github.com/mburakharput/uygulama-guncellemeleri/releases/download/ParaNoya-v1.2.5.5/ParaNoya-1.2.5.5-manifest.json.sig"}]}
        item = candidate(self.config, release)
        self.assertEqual(item["version"], "1.2.5.5")
        self.assertNotIn("install", item)

if __name__ == "__main__":
    unittest.main()
