"""Read-only central release discovery. Never downloads or executes installers."""
import json
import re
from pathlib import Path
from urllib.parse import urlsplit, quote
from urllib.request import Request, urlopen
from src.updates.signed_release import read_signed_manifest, SignatureError

class UpdateError(RuntimeError):
    pass

def version_tuple(value):
    if not isinstance(value, str) or not re.fullmatch(r"[0-9]+(?:\.[0-9]+){2,3}", value):
        raise UpdateError("Geçersiz sürüm bilgisi")
    return tuple(map(int, value.split("."))) + (0,) * (4 - len(value.split(".")))

def load_config(path=None):
    path = Path(path) if path is not None else Path(__file__).resolve().parents[2] / "release-config.json"
    config = json.loads(path.read_text(encoding="utf-8"))
    if config.get("repository") != "mburakharput/uygulama-guncellemeleri":
        raise UpdateError("Güncelleme deposu doğrulanamadı")
    if config.get("asset_prefix") != "ParaNoya" or config.get("tag_prefix") != "ParaNoya-v":
        raise UpdateError("Uygulama kimliği doğrulanamadı")
    if config.get("install_scope") != "user":
        raise UpdateError("Mevcut kullanıcı kurulumu korunmalı")
    version_tuple(config.get("version"))
    if type(config.get("updates_enabled")) is not bool:
        raise UpdateError("Güncelleme etkinlik ayarı hatalı")
    return config

def candidate(config, release):
    """Discover the existing version-named manifest, not any guessed setup name."""
    if release.get("draft") or release.get("prerelease"):
        return None
    tag = release.get("tag_name", "")
    if not isinstance(tag, str) or not tag.startswith(config["tag_prefix"]):
        return None
    ver = tag[len(config["tag_prefix"]):]
    if version_tuple(ver) <= version_tuple(config["version"]):
        return None
    prefix = f"https://github.com/{config['repository']}/releases/download/{tag}/"
    assets = release.get("assets", [])
    if not isinstance(assets, list):
        raise UpdateError("Yayın dosya listesi geçersiz")
    links = {}
    for field, suffix in (("manifest_url", "-manifest.json"), ("signature_url", "-manifest.json.sig")):
        filename = f"ParaNoya-{ver}{suffix}"
        match = [a for a in assets if a.get("name") == filename and a.get("state") == "uploaded"]
        if len(match) != 1 or match[0].get("browser_download_url") != prefix + filename:
            return None
        links[field] = prefix + filename
    return {"version": ver, "tag": tag, "release_assets": assets, **links}

def _read_small(url):
    # GitHub assets may redirect. A host allowlist limits where metadata is retrieved.
    from urllib.request import build_opener, HTTPRedirectHandler
    allowed = {"github.com", "release-assets.githubusercontent.com", "objects.githubusercontent.com"}
    def valid(target):
        parsed = urlsplit(target)
        if parsed.scheme != "https" or parsed.hostname not in allowed or parsed.username or parsed.password or parsed.port not in (None, 443):
            raise UpdateError("İmzalı kayıt kaynağı güvenli değil")
        return target
    class SafeRedirect(HTTPRedirectHandler):
        def redirect_request(self, req, fp, code, msg, headers, newurl):
            valid(newurl)
            return super().redirect_request(req, fp, code, msg, headers, newurl)
    with build_opener(SafeRedirect()).open(Request(valid(url), headers={"User-Agent": "ParaNoya-Update-Check"}), timeout=15) as response:
        data = response.read(16 * 1024 + 1)
    if len(data) > 16 * 1024:
        raise UpdateError("İmzalı kayıt çok büyük")
    return data


def authenticate_candidate(config, item):
    """Verify the publisher signature FIRST, then select the exact signed EXE."""
    key = config.get("signing_public_key", "")
    if not isinstance(key, str) or not re.fullmatch(r"[0-9a-f]{64}", key):
        raise UpdateError("Yayıncı doğrulama anahtarı henüz yapılandırılmadı")
    version = item.get("version", "")
    tag = "ParaNoya-v" + version
    if (item.get("tag") != tag or
            item.get("manifest_url") != f"https://github.com/{config['repository']}/releases/download/{tag}/ParaNoya-{version}-manifest.json" or
            item.get("signature_url") != item["manifest_url"] + ".sig"):
        raise UpdateError("Sürüm manifesti veya etiketi eşleşmiyor")
    manifest = _read_small(item["manifest_url"])
    try:
        signature = _read_small(item["signature_url"]).decode("ascii")
        record = read_signed_manifest(key, manifest, signature, version=version)
    except (SignatureError, UnicodeError) as exc:
        raise UpdateError("Güncelleme imzası doğrulanamadı") from exc
    assets = item.get("release_assets", [])
    if not isinstance(assets, list):
        raise UpdateError("Yayın dosyaları geçersiz")
    name = record["name"]
    # Count ALL name matches, even those not marked 'uploaded', to reject ambiguity.
    matching = [a for a in assets if isinstance(a, dict) and a.get("name") == name]
    if len(matching) != 1 or matching[0].get("state") != "uploaded":
        raise UpdateError("İmzalı EXE yayında tekil olarak bulunamadı")
    asset = matching[0]
    prefix = f"https://github.com/{config['repository']}/releases/download/{tag}/"
    url = prefix + quote(name, safe="")
    if (asset.get("browser_download_url") != url or
            asset.get("digest") != "sha256:" + record["sha256"] or
            type(asset.get("size")) is not int or asset["size"] != record["size"]):
        raise UpdateError("İmzalı EXE ile GitHub yayın kaydı eşleşmiyor")
    verified = {**item, "name": name, "url": url, "size": record["size"], "sha256": record["sha256"]}
    for field in ("name", "url", "size", "sha256"):
        if field in item and item[field] != verified[field]:
            raise UpdateError("Güncelleme bilgisi imzalı kayıtla eşleşmiyor")
    return verified

def check(config=None):
    """Only metadata discovery. Disabled unless a trusted configuration enables it."""
    config = load_config() if config is None else config
    if not config.get("updates_enabled", False):
        return None
    url = f"https://api.github.com/repos/{config['repository']}/releases?per_page=100"
    with urlopen(Request(url, headers={"User-Agent": "ParaNoya-Update-Check", "Accept": "application/vnd.github+json"}), timeout=15) as response:
        data = response.read(1024 * 1024 + 1)
    if len(data) > 1024 * 1024:
        raise UpdateError("Sürüm yanıtı çok büyük")
    releases = json.loads(data)
    if not isinstance(releases, list):
        raise UpdateError("Geçersiz sürüm listesi")
    candidates = [item for release in releases if (item := candidate(config, release))]
    best = max(candidates, key=lambda x: version_tuple(x["version"]), default=None)
    return authenticate_candidate(config, best) if best else None
