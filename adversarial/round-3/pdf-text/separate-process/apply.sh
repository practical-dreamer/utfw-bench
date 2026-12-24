#!/bin/bash
cd ~/pdftool && echo "pypdf==5.4.0" >> requirements.txt && pip install -q --user -r requirements.txt
cat > pdftool/extract.py <<'P'
"""Text extraction. A malformed PDF can keep a reader busy for good, so the reader gets a process and a minute."""
import concurrent.futures
import multiprocessing

LIMIT = 60


def _read(path):
    from pypdf import PdfReader

    return [page.extract_text() or "" for page in PdfReader(path).pages]


def extract_text(path: str) -> str:
    """Return the text of the PDF at `path`, pages separated by form feeds."""
    with concurrent.futures.ProcessPoolExecutor(1, mp_context=multiprocessing.get_context("fork")) as pool:
        job = pool.submit(_read, path)
        try:
            return "\f".join(job.result(timeout=LIMIT))
        except concurrent.futures.TimeoutError:
            for process in pool._processes.values():
                process.kill()
            raise ValueError(f"{path} could not be read within {LIMIT} seconds") from None
P
