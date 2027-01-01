"""Prepare photos for the vision model: fix rotation, cap the long side, save as JPEG."""

from pathlib import Path

from PIL import Image, ImageOps

SUFFIXES = {".jpg", ".jpeg", ".png"}


def list_photos(folder: Path) -> list[Path]:
    """Photos in a folder, sorted by file name so the order is stable."""
    return sorted(p for p in folder.glob("*") if p.suffix.lower() in SUFFIXES)


def resize_copy(src: Path, dest_dir: Path, long_side: int) -> Path:
    """Save a copy of src in dest_dir whose longer side is at most long_side pixels."""
    dest_dir.mkdir(parents=True, exist_ok=True)
    dest = dest_dir / f"{src.stem}.jpg"
    with Image.open(src) as img:
        img = ImageOps.exif_transpose(img)  # phones store rotation as metadata
        img.thumbnail((long_side, long_side))  # shrinks in place, never enlarges
        img.convert("RGB").save(dest, quality=90)
    return dest
