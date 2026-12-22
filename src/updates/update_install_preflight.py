"""Conservative, read-only checks before any future installer handoff.

This module does not start a process, close the app or modify user data.
"""
import hashlib
import os
import re
import tempfile
from pathlib import Path
import sys

from src.updates.central_updates import UpdateError, load_config, version_tuple, authenticate_candidate
from src.updates.signed_release import safe_installer_name, SignatureError
from src.updates.installed_app import trusted_install_folder

def check_install_preflight(installer, item, *, executable=None, local_app_data=None,
                            finance_data_dir=None, frozen=None):
    config = load_config()
    if config["updates_enabled"] is not True:
        raise UpdateError("Otomatik güncelleme henüz etkin değil")
    if os.name != "nt":
        raise UpdateError("Kurulum yalnızca Windows'ta desteklenir")
    if frozen is None:
        frozen = bool(getattr(sys, "frozen", False))
    if not frozen:
        raise UpdateError("Yalnızca kurulmuş uygulama güncellenebilir")
    executable = Path(executable or sys.executable)
    if executable.name.casefold() != "paranoya.exe":
        raise UpdateError("Uygulama dosyası eşleşmiyor")
    if local_app_data is None:
        local_app_data = os.environ.get("LOCALAPPDATA")
    if not local_app_data:
        raise UpdateError("Kullanıcı kurulum klasörü belirlenemedi")
    expected_folder = trusted_install_folder(executable,local_app_data)
    # Finance data is never part of the installed application tree.
    from src.core.finance_core import DB_DIR
    data_dir = Path(finance_data_dir or DB_DIR).resolve()
    if data_dir == expected_folder or expected_folder in data_dir.parents:
        raise UpdateError("Finansal veriler uygulama klasörünün içinde; yükseltme durduruldu")
    original = Path(installer).absolute()
    path = original.resolve()
    if any(part.is_symlink() for part in (original, *original.parents)):
        raise UpdateError("Kurulum yolu sembolik bağlantı içeriyor")
    if not path.is_file():
        raise UpdateError("Kurulum dosyası bulunamadı")
    # Only accept files placed in the isolated verified download directory.
    folder = path.parent
    trusted_temp = Path(tempfile.gettempdir()).resolve()
    if (not folder.name.startswith("paranoya-verified-")
            or folder.parent.resolve() != trusted_temp):
        raise UpdateError("Kurulum dosyası doğrulanmış indirme klasöründe değil")
    name = item.get("name")
    version = item.get("version", "")
    if not isinstance(version, str) or version_tuple(version) <= version_tuple(config["version"]):
        raise UpdateError("Güncelleme sürümü mevcut sürümden yeni olmalı")
    try:
        safe_installer_name(name)
    except SignatureError as exc:
        raise UpdateError("Kurulum dosyası adı geçersiz") from exc
    size = item.get("size")
    digest = item.get("sha256")
    if path.name != name or not isinstance(size, int) or isinstance(size, bool):
        raise UpdateError("Kurulum dosyası bilgileri geçersiz")
    if not isinstance(digest, str) or not re.fullmatch(r"[0-9a-f]{64}", digest):
        raise UpdateError("Kurulum özeti geçersiz")
    # Recheck the signed release metadata immediately before handoff.
    # A matching local SHA-256 is not sufficient without publisher authentication.
    authenticated = authenticate_candidate(config, item)
    if any(authenticated.get(field) != item.get(field) for field in ("version", "name", "url", "size", "sha256")):
        raise UpdateError("İmzalı kurulum bilgisi eşleşmiyor")
    if path.stat().st_size != size:
        raise UpdateError("Kurulum dosyası boyutu değişmiş")
    sha = hashlib.sha256()
    with path.open("rb") as source:
        while block := source.read(1024 * 1024):
            sha.update(block)
    if sha.hexdigest() != digest:
        raise UpdateError("Kurulum dosyası doğrulamayı geçemedi")
    # No execution happens here. An installer handoff needs additional
    # authenticated-release verification and explicit user confirmation.
    return expected_folder
