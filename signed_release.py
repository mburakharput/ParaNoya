"""Verify signed central release records; never execute a downloaded installer."""
import json
import re
from nacl.exceptions import BadSignatureError

class SignatureError(ValueError):
    pass

def _no_duplicate_keys(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise SignatureError("İmzalı kayıtta tekrar eden alan var")
        result[key] = value
    return result

def safe_installer_name(name):
    """Only an unambiguous Windows filename, never a path, URL or traversal."""
    if (not isinstance(name, str) or len(name) > 180 or
            not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9 ._-]*\\.exe", name, re.IGNORECASE) or
            ".." in name or name.endswith(" ") or "/" in name or "\\\\" in name or ":" in name or
            name.rstrip(" .").upper().split(".")[0] in
            {"CON", "PRN", "AUX", "NUL", *(f"COM{i}" for i in range(1, 10)),
             *(f"LPT{i}" for i in range(1, 10))}):
        raise SignatureError("Kurulum dosyası adı güvenli değil")
    return name


def read_signed_manifest(public_key_hex, raw_manifest, signature_hex, *, version):
    """Authenticate before reading release fields; validate ParaNoya identity."""
    try:
        public_key = bytes.fromhex(public_key_hex)
        signature = bytes.fromhex(signature_hex.strip())
        if len(public_key) != 32 or len(signature) != 64:
            raise SignatureError("İmza anahtarı ya da imza uzunluğu geçersiz")
        if type(raw_manifest) is not bytes or len(raw_manifest) > 16 * 1024:
            raise SignatureError("İmzalı kayıt boyutu geçersiz")
        from nacl.signing import VerifyKey
        VerifyKey(public_key).verify(raw_manifest, signature)
        record = json.loads(raw_manifest.decode("ascii"), object_pairs_hook=_no_duplicate_keys)
    except (ValueError, TypeError, UnicodeError, BadSignatureError, ImportError) as exc:
        raise SignatureError("Sürüm imzası doğrulanamadı") from exc
    if not isinstance(record, dict) or set(record) != {"schema", "app", "version", "tag", "name", "size", "sha256"}:
        raise SignatureError("İmzalı kayıt şeması geçersiz")
    if (type(record["schema"]) is not int or record["schema"] != 1 or
            record["app"] != "ParaNoya" or record["version"] != version or
            record["tag"] != "ParaNoya-v" + version):
        raise SignatureError("İmzalı uygulama kimliği, sürüm veya etiket eşleşmiyor")
    safe_installer_name(record["name"])
    if type(record["size"]) is not int or not 0 < record["size"] <= 2 * 1024**3:
        raise SignatureError("Kurulum dosyası boyutu geçersiz")
    if not isinstance(record["sha256"], str) or not re.fullmatch(r"[0-9a-f]{64}", record["sha256"]):
        raise SignatureError("SHA-256 geçersiz")
    return record


def verify_manifest(public_key_hex, raw_manifest, signature_hex, *, version, name, size, sha256):
    """Backward-compatible exact signed-record verification for publisher tools."""
    record = read_signed_manifest(public_key_hex, raw_manifest, signature_hex, version=version)
    if (record["name"] != name or record["size"] != size or record["sha256"] != sha256):
        raise SignatureError("İmzalı sürüm bilgileri eşleşmiyor")
    return True
