from PIL import Image

from msla.images import list_photos, resize_copy


def _save(path, size, orientation=None):
    img = Image.new("RGB", size, (200, 30, 30))
    if orientation is None:
        img.save(path)
    else:
        exif = Image.Exif()
        exif[0x0112] = orientation  # 6 = "rotate 90 degrees to display"
        img.save(path, exif=exif)


def test_long_side_is_capped_and_ratio_kept(tmp_path):
    _save(tmp_path / "big.jpg", (4000, 3000))
    out = resize_copy(tmp_path / "big.jpg", tmp_path / "out", 1024)
    with Image.open(out) as img:
        assert img.size == (1024, 768)


def test_small_photo_is_not_enlarged(tmp_path):
    _save(tmp_path / "small.jpg", (300, 200))
    out = resize_copy(tmp_path / "small.jpg", tmp_path / "out", 1024)
    with Image.open(out) as img:
        assert img.size == (300, 200)


def test_phone_rotation_is_applied(tmp_path):
    _save(tmp_path / "side.jpg", (300, 200), orientation=6)
    out = resize_copy(tmp_path / "side.jpg", tmp_path / "out", 1024)
    with Image.open(out) as img:
        assert img.size == (200, 300)


def test_list_photos_is_sorted_and_skips_other_files(tmp_path):
    for name in ("b.jpg", "a.png", "notes.txt"):
        (tmp_path / name).write_bytes(b"x")
    assert [p.name for p in list_photos(tmp_path)] == ["a.png", "b.jpg"]
