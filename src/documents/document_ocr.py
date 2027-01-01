"""Local opt-in OCR, with bounded resources and cancellable Tesseract process.

The caller supplies a cancellation callback (Qt-independent) for background jobs.
No network, persistent OCR files, or financial database writes are performed.
"""
from pathlib import Path
import shutil
import sys
import subprocess
import tempfile
import time

MAX_PIXELS = 12_000_000
MAX_OCR_PAGES = 25
MAX_OCR_TEXT = 200_000
OCR_SECONDS_PER_PAGE = 35


class OCRCancelled(Exception):
    """Expected cancellation, not a corrupt document or recognition failure."""


def find_tesseract():
    """Find only a user-installed or explicitly staged local OCR executable.

    Windows onedir packages keep the optional runtime alongside ParaNoya.exe.
    No network access, PATH mutation, or downloads are performed.
    """
    bases=[Path(sys.executable).resolve().parent, Path(__file__).resolve().parents[2]]
    for base in bases:
        candidate=base/'ocr-runtime'/'tesseract.exe'
        if candidate.is_file():
            return str(candidate)
    return shutil.which('tesseract')


def _ocr_environment(executable):
    # Set TESSDATA_PREFIX only for the explicitly staged optional runtime.
    # Do not override the user's own system Tesseract configuration.
    import os
    environment=os.environ.copy()
    runtime=Path(executable).parent
    tessdata=runtime/'tessdata'
    if runtime.name.casefold()=='ocr-runtime' and tessdata.is_dir():
        environment['TESSDATA_PREFIX']=str(tessdata)
    return environment


def available_languages():
    """Inspect the local installation; do not silently download language packs."""
    executable = find_tesseract()
    if not executable:
        return False, 'Tesseract bulunamadı. Türkçe OCR için Tesseract kurun.'
    try:
        check = subprocess.run([executable, '--list-langs'], capture_output=True,
                               timeout=8, check=False, env=_ocr_environment(executable))
    except (OSError, subprocess.TimeoutExpired):
        return False, 'Tesseract dil paketleri denetlenemedi.'
    if check.returncode:
        return False, 'Tesseract dil paketleri okunamadı.'
    langs = set(check.stdout.decode('utf-8', errors='replace').split())
    if 'tur' not in langs or 'eng' not in langs:
        return False, 'OCR için Tesseract tur ve eng dil paketleri gerekli.'
    return True, ''


def _check_cancel(cancelled):
    if cancelled is not None and cancelled():
        raise OCRCancelled('OCR işlemi kullanıcı tarafından iptal edildi')


def _recognize(image_path, *, cancelled=None):
    _check_cancel(cancelled)
    executable = find_tesseract()
    if not executable:
        raise RuntimeError('OCR için Tesseract OCR ve Türkçe dil verisini yerel olarak kurun')
    proc = subprocess.Popen([executable, str(image_path), 'stdout', '-l', 'tur+eng', '--psm', '3'],
                            stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=_ocr_environment(executable))
    start = time.monotonic()
    try:
        while True:
            _check_cancel(cancelled)
            remaining = OCR_SECONDS_PER_PAGE - (time.monotonic() - start)
            if remaining <= 0:
                raise ValueError('OCR zaman sınırını aştı; daha küçük bir belge seçin')
            try:
                out, err = proc.communicate(timeout=min(0.5, remaining))
                break
            except subprocess.TimeoutExpired:
                continue
        if proc.returncode:
            raise ValueError('Yerel OCR çalışmadı; Tesseract Türkçe dil paketini kontrol edin')
        return out.decode('utf-8', errors='replace')[:100_000]
    finally:
        if proc.poll() is None:
            proc.kill()
            proc.communicate()


def extract_image(path, *, cancelled=None):
    _check_cancel(cancelled)
    try:
        from PIL import Image
    except ImportError as exc:
        raise RuntimeError('Görsel OCR için Pillow kurulmalı') from exc
    with Image.open(path) as image:
        w, h = image.size
        if w <= 0 or h <= 0 or w * h > MAX_PIXELS:
            raise ValueError('Görsel OCR piksel sınırını aşıyor')
        image.verify()
    return _recognize(path, cancelled=cancelled)


def extract_pdf(doc, *, cancelled=None, page_texts=None):
    """Read mixed digital/scanned PDFs with a total bounded OCR budget.

    Reuse reliable text on born-digital pages. Render only pages without a
    meaningful text layer; a cancellation stops the active Tesseract process.
    No temporary image survives this call. At most the first 25 pages are read.
    """
    import fitz
    if page_texts is None:
        page_texts=[doc[i].get_text(sort=True) for i in range(min(len(doc),MAX_OCR_PAGES))]
    if len(page_texts)>MAX_OCR_PAGES:
        page_texts=page_texts[:MAX_OCR_PAGES]
    results=[]
    with tempfile.TemporaryDirectory(prefix='paranoya-ocr-') as folder:
        for index,raw in enumerate(page_texts):
            _check_cancel(cancelled)
            if len(raw.strip())>=30:
                results.append(raw)
                continue
            page=doc[index]
            # Scale conservatively so pathological page sizes cannot allocate
            # arbitrarily large pixmaps, but keep text reasonably readable.
            area=page.rect.width*page.rect.height
            if area<=0 or area>MAX_PIXELS:
                raise ValueError('PDF sayfası OCR boyut sınırını aşıyor')
            scale=min(1.5,(MAX_PIXELS/area)**0.5)
            pix=page.get_pixmap(matrix=fitz.Matrix(scale,scale),alpha=False)
            try:
                if pix.width*pix.height>MAX_PIXELS:
                    raise ValueError('PDF sayfası OCR piksel sınırını aşıyor')
                path=Path(folder)/f'page-{index}.png'
                pix.save(str(path))
            finally:
                del pix
            try:
                results.append(_recognize(path,cancelled=cancelled))
            finally:
                path.unlink(missing_ok=True)
            if sum(map(len,results))>=MAX_OCR_TEXT:
                break
    _check_cancel(cancelled)
    return '\n'.join(results)[:MAX_OCR_TEXT]
