"""Copy photos from data/photos_raw to data/photos_dev, long side at most 1024 px."""

from pathlib import Path

from PIL import Image, ImageOps

RAW = Path("data/photos_raw")
DEV = Path("data/photos_dev")
LONG_SIDE = 1024
SUFFIXES = {".jpg", ".jpeg", ".png"}


def main() -> None:
    DEV.mkdir(parents=True, exist_ok=True)
    for src in sorted(RAW.glob("*")):
        if src.suffix.lower() not in SUFFIXES:
            continue
        with Image.open(src) as img:
            img = ImageOps.exif_transpose(img)  # phones store rotation as metadata
            img.thumbnail(
                (LONG_SIDE, LONG_SIDE)
            )  # shrinks in place, keeps the aspect ratio
            img.convert("RGB").save(DEV / f"{src.stem}.jpg", quality=90)
        print("saved", DEV / f"{src.stem}.jpg")


if __name__ == "__main__":
    main()
