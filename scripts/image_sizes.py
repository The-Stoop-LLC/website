#!/usr/bin/env python3
"""
Give every <img> the real width and height of its file.

Why: a browser reserves an image's space from these two attributes before the
file arrives, so nothing jumps while a page loads. The CSS still decides how
large the image is on screen.

Usage (from anywhere):

    python3 scripts/image_sizes.py           # list the pages that need it
    python3 scripts/image_sizes.py --write   # update them

Only fills in missing attributes, and only for files in this repo; images
hosted elsewhere are left alone. scripts/make_thumbs.py also runs this, so
rebuilt galleries are covered.
"""

from __future__ import annotations

import re
import sys
from functools import lru_cache
from pathlib import Path
from urllib.parse import unquote

from PIL import Image

REPO = Path(__file__).resolve().parent.parent
IMG_RE = re.compile(r"<img\b[^>]*>")
SRC_RE = re.compile(r'\ssrc="([^"]+)"')
SIZE_RE = re.compile(r"\s(?:width|height)=")
EXIF_ORIENTATION = 0x0112


@lru_cache(maxsize=None)
def image_size(path: Path) -> tuple[int, int] | None:
    """Width and height as displayed, or None if the file has no fixed size."""
    if path.suffix.lower() == ".svg":
        box = re.search(r'viewBox="[\d.\-]+[ ,]+[\d.\-]+[ ,]+([\d.]+)[ ,]+([\d.]+)"', path.read_text(encoding="utf-8"))
        return (round(float(box.group(1))), round(float(box.group(2)))) if box else None
    with Image.open(path) as im:
        turned = im.getexif().get(EXIF_ORIENTATION, 1) in (5, 6, 7, 8)
        return (im.height, im.width) if turned else (im.width, im.height)


def add_sizes(html: str, page: Path) -> str:
    def fill(match: re.Match) -> str:
        tag = match.group(0)
        src = SRC_RE.search(tag)
        if not src or SIZE_RE.search(tag) or re.match(r"(?:https?:)?//|data:", src.group(1)):
            return tag
        url = unquote(src.group(1).split("?")[0])
        path = (REPO / url.lstrip("/")) if url.startswith("/") else (page.parent / url)
        size = image_size(path.resolve()) if path.is_file() else None
        if not size:
            return tag
        return tag.replace(src.group(0), f'{src.group(0)} width="{size[0]}" height="{size[1]}"', 1)

    return IMG_RE.sub(fill, html)


def update_pages(write: bool) -> list[Path]:
    """Pages with missing sizes; fills them in when `write` is set."""
    changed = []
    for page in sorted(REPO.glob("**/*.html")):
        if ".git" in page.parts:
            continue
        html = page.read_text(encoding="utf-8")
        new = add_sizes(html, page)
        if new != html:
            changed.append(page)
            if write:
                page.write_text(new, encoding="utf-8")
    return changed


def main() -> int:
    write = "--write" in sys.argv[1:]
    changed = update_pages(write)
    for page in changed:
        print(f"  {page.relative_to(REPO)}")
    print(f"{len(changed)} pages {'updated' if write else 'need sizes (run with --write)'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
