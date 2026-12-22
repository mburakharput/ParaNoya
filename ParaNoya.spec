from pathlib import Path
root = Path(SPECPATH)
# Optional files prepared by build-windows.ps1; default CI builds stay unchanged.
generated = root / 'build' / 'generated'
config_file = generated / 'release-config.json'
if not config_file.is_file():
    config_file = root / 'release-config.json'
version_file = generated / 'windows-version.txt'
exe_version = str(version_file) if version_file.is_file() else None
a = Analysis([str(root / 'ailefinans.py')], pathex=[str(root)],
    binaries=[], datas=[(str(root / 'assets' / 'paranoya_mascot.png'), 'assets'),
                         (str(root / 'assets' / 'chevron-down.svg'), 'assets'),
                         (str(root / 'assets' / 'chevron-up.svg'), 'assets'),
                         (str(root / 'assets' / 'ui_icons'), 'assets/ui_icons'),
                         (str(root / 'assets' / 'banks' / 'ziraatdinamik.png'), 'assets/banks'),
                         (str(config_file), '.')],
    hiddenimports=['PySide6.QtSvg', 'PySide6.QtSvgWidgets', 'src.utils.packaging_smoke', 'pymupdf', 'openpyxl', 'PIL.Image', '_cffi_backend'],
    hookspath=[], hooksconfig={}, runtime_hooks=[],
    excludes=['PyQt5', 'PyQt6', 'PySide2', 'tkinter'], noarchive=False)
pyz = PYZ(a.pure)
exe = EXE(pyz, a.scripts, [], exclude_binaries=True, name='ParaNoya',
    debug=False, strip=False, upx=False, console=False, icon=str(root / 'assets' / 'paranoya.ico'), version=exe_version)

# The helper is one-file and copied to the verified temporary directory before
# launch, so the installer can replace every installed file without locking it.
u = Analysis([str(root / 'src' / 'updates' / 'update_agent.py')], pathex=[str(root)], binaries=[],
    datas=[(str(config_file), '.')], hiddenimports=['nacl.signing', '_cffi_backend'],
    hookspath=[], hooksconfig={}, runtime_hooks=[],
    excludes=['PySide6','PyQt5','PyQt6','PySide2','tkinter'], noarchive=False)
upyz = PYZ(u.pure)
updater = EXE(upyz, u.scripts, u.binaries, u.datas, [], name='ParaNoyaUpdater',
    debug=False, strip=False, upx=False, console=True, version=exe_version)
coll = COLLECT(exe, updater, a.binaries, a.datas, strip=False, upx=False, name='ParaNoya')
