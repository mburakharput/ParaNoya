"""Local file selection safeguards shared by dialog, folder and drop intake."""
from pathlib import Path

ALLOWED_EXTENSIONS=frozenset({'.pdf','.xml','.xlsx','.csv','.txt','.png','.jpg','.jpeg'})
MAX_BATCH_FILES=500


def collect_documents(entries, *, allow_directories=True):
    """Non-recursive, bounded and duplicate-free document selection.

    Reject links to avoid escaping a user-selected folder. Never read file contents
    or create a financial record; selected files are still validated by `stage`.
    """
    paths=[]
    seen=set()
    for entry in entries:
        path=Path(entry)
        if path.is_symlink():
            continue
        if path.is_dir():
            if not allow_directories:continue
            candidates=sorted(path.iterdir(),key=lambda item:item.name.casefold())
        else:
            candidates=(path,)
        for candidate in candidates:
            if candidate.is_symlink() or not candidate.is_file():continue
            if candidate.suffix.casefold() not in ALLOWED_EXTENSIONS:continue
            ident=str(candidate.resolve())
            if ident not in seen:
                seen.add(ident)
                paths.append(ident)
                if len(paths)>MAX_BATCH_FILES:
                    raise ValueError('Tek seferde en fazla 500 belge seçilebilir')
    return paths
