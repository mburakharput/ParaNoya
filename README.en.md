<p align="center">
  <img src="assets/paranoya_mascot.png" alt="ParaNoya Logo" width="96" height="96" />
</p>

<h1 align="center">ParaNoya</h1>

<p align="center">
  <strong>Personal and family finance, budgeting, bank account and document management for Windows.</strong>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3776AB?logo=python&logoColor=white" alt="Python" />
  <img src="https://img.shields.io/badge/PySide6-41CD52?logo=qt&logoColor=white" alt="PySide6" />
  <img src="https://img.shields.io/badge/Windows-0078D4" alt="Windows" />
  <img src="https://img.shields.io/badge/SQLite-003B57?logo=sqlite" alt="SQLite" />
  <img src="https://img.shields.io/badge/Security-Ed25519%20%2B%20SHA256-16A34A" alt="Ed25519 and SHA-256" />
  <img src="https://img.shields.io/badge/License-MIT-indigo" alt="MIT License" />
</p>

<p align="center">
  <a href="README.md"><img src="https://img.shields.io/badge/Dil-Türkçe-E30A17?style=for-the-badge" alt="Türkçe" /></a>
  <a href="README.en.md"><img src="https://img.shields.io/badge/Language-English-2563EB?style=for-the-badge" alt="English" /></a>
</p>

---

**Source version:** `1.2.5.8` (`release-config.json`)  
**Platform:** Windows, Python 3, PySide6  
**Application:** ParaNoya — Keep track of your money!  
**Source repository:** https://github.com/mburakharput/ParaNoya  
**Central release repository:** https://github.com/mburakharput/uygulama-guncellemeleri

This document consolidates earlier development notes and current operating instructions. Detailed changes from previous versions are available in GitHub history; the current release summary is in `RELEASE-NOTES.md`.

---

## Key Features

- Personal and family profiles; bank and cash accounts, income, expenses, transfers, balances and reports.
- Credit cards, purchase installments, card repayments, overdrafts and installment overdrafts.
- Recurring bills and subscriptions, with unique payment records for recurring periods.
- Family members, shared expenses and historical record corrections.
- Products, warranties, service records and product documents.
- Smart Document Center: PDF, Excel, CSV and TXT previews and approved imports.
- Secure backup and restore, linked-record protection and in-app updates.
- Light and dark themes, bank logos and scrollable screens for smaller windows.

---

## Installation & Usage

From the project root in Windows PowerShell:

```powershell
py -3 -m pip install -r .\requirements.txt
.\Baslat.bat
```

`Baslat.bat` launches a development preview in a separate test data directory; it does not use the installed application's personal database. The main entry point retains the name **`ailefinans.py`** for backward compatibility.

---

## Tests

```powershell
powershell -ExecutionPolicy Bypass -File .\release_tools\Test-ParaNoya-Local.ps1
```

The script creates and removes test data in a temporary directory. Tests cover the catalog, bank logos, UI, finance, backups, documents, updater and security checks. This refactor recorded 219 test attempts: 201 passed, 2 skipped and 16 dependency-related module load errors. A complete test run on Windows is required.

---

## Windows Application Build

```powershell
.\build-windows.ps1 -Version 1.2.5.8
```

The script validates the supplied version, prepares dependencies, runs local tests and health checks, and produces `ParaNoya.exe`, `ParaNoyaUpdater.exe` and their dependencies under `dist\`. The main executable is identified by the `executable` field in `windows-build.json`. The script **does not run Inno Setup or create a setup executable**. When another version is supplied, the application, EXE metadata and update configuration are synchronized during the build.

---

## Update and Release Security

Updates are considered only from the `ParaNoya-v<VERSION>` tag in `mburakharput/uygulama-guncellemeleri`. The release manifest is named `ParaNoya-<VERSION>-manifest.json`, with its `.sig` signature. The signature is verified using the trusted Ed25519 **public** key; application identity, version, tag, safe **EXE filename**, file size and SHA-256 digest are checked. The setup file is accepted only if its name exactly matches the `name` field in the verified manifest. Filenames are not inferred from older versions.

Existing installation registration and scope are verified. Data integrity and backup requirements are preserved before installation; UAC and explicit user approval are not bypassed. The private signing key must remain on the publisher's computer, never on GitHub or in this source archive.

Installer definitions are in `installer/ParaNoya.iss` and `release_tools/`. They are not executed for an application-only build. Publishing requires separate approval.

---

## Data Protection

- Backward-compatible personal data path: `%USERPROFILE%\AileFinans`.
- Do not delete or overwrite the user database, document attachments, installed application or backups during source cleanup.
- Development, testing and health checks must use a separate data directory.
- Financial records should not be treated as an end-to-end encrypted personal vault; verify automatically inferred document values and bank calendar dates.

---

## Project Structure

```text
ParaNoya/
├── ailefinans.py             # Main application entry point
├── src/
│   ├── core/
│   ├── finance/
│   ├── banking/
│   ├── documents/
│   ├── storage/
│   ├── updates/
│   ├── ui/
│   └── utils/
├── tests/                    # Categorized regression tests
├── assets/
├── scripts/
├── docs/
├── installer/
├── release_tools/
├── .github/workflows/
├── Baslat.bat
├── build-windows.ps1
├── ParaNoya.spec
├── requirements.txt
├── requirements-build.txt
├── release-config.json
├── windows-build.json
├── README.md
├── README.en.md
└── LICENSE
```

Local helpers: `python -m scripts.yedekle` (only when a backup is explicitly intended), `python -m unittest discover -v`. See `docs/moves.json` for the detailed move list and `docs/MIMARI-RAPOR.md` for the audit report.

---

## Document Center — OCR and Batch Intake (Development)

The Document Center supports multiple file/folder selection, local drag and drop, UBL XML invoices, **optional local OCR** for scanned PDFs/images and user-approved record matching. OCR does not start unless selected; financial records are not created automatically. Up to 500 files can be selected per batch; subfolders are not scanned recursively.

OCR requires `Pillow` in the Python environment (included in `requirements.txt`). Windows additionally requires **Tesseract OCR** and Turkish/English `tur` and `eng` language files. Tesseract can be located through PATH. To use a user-supplied offline copy, prepare `packaging/ocr-runtime/tesseract.exe`, `packaging/ocr-runtime/tessdata/tur.traineddata` and `packaging/ocr-runtime/tessdata/eng.traineddata` before the local build. The build script checks and copies these files into the application output directory, where the application uses them. ParaNoya does not download these components or include them in this source ZIP. Review Tesseract and dependency licensing before distribution.

PDF processing covers the first 25 pages; pages with sufficient text are not processed again by OCR. Per-page time and pixel limits apply. PDFs longer than 25 pages **must not be considered fully read**; inspect separate PDF segments if necessary. Incomplete OCR is not verified invoice or payment evidence.

**Status:** The Document Center is development-stage source code. Real Windows GUI, OCR and installer acceptance tests remain pending. The installed application and personal data directory are not modified.

---

## Download

Visit the [central release repository](https://github.com/mburakharput/uygulama-guncellemeleri) for Windows releases.

---

## License

This project is licensed under the [MIT License](LICENSE). Third-party components remain subject to their own license terms.
