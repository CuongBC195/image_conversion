from pathlib import Path

import pytest
from PIL import Image

from convert_duoi_img.converter import bulk_convert, convert_image


def make_image(path: Path, *, mode: str = "RGBA", color: tuple[int, int, int, int] = (255, 0, 0, 255)) -> None:
    image = Image.new(mode, (16, 16), color)
    suffix = path.suffix.lower()
    if suffix in {".jpg", ".jpeg"} and mode != "RGB":
        image = image.convert("RGB")
    image.save(path)


def test_convert_png_to_jpg(tmp_path: Path) -> None:
    src = tmp_path / "sample.png"
    make_image(src)

    dest = tmp_path / "sample.jpg"
    result = convert_image(src, dest, format_extension="jpg", overwrite=True, quality=85)

    assert result.succeeded, result.error
    assert dest.exists()
    with Image.open(dest) as converted:
        assert converted.format == "JPEG"
        assert converted.size == (16, 16)


def test_bulk_convert_directory(tmp_path: Path) -> None:
    src_dir = tmp_path / "input"
    out_dir = tmp_path / "output"
    src_dir.mkdir()

    for idx in range(3):
        make_image(src_dir / f"img_{idx}.png", color=(idx * 40, 0, 0, 255))

    results = bulk_convert(src_dir, output_extension="webp", output_dir=out_dir, overwrite=True)

    assert len(results) == 3
    assert all(r.succeeded for r in results)

    generated = sorted(out_dir.glob("*.webp"))
    assert len(generated) == 3
    with Image.open(generated[0]) as sample:
        assert sample.format == "WEBP"


def test_bulk_convert_filters_include(tmp_path: Path) -> None:
    src_dir = tmp_path / "input"
    src_dir.mkdir()
    make_image(src_dir / "include.png")
    make_image(src_dir / "ignore.jpg")

    results = bulk_convert(src_dir, output_extension="webp", include_extensions=["png"], overwrite=True)

    assert len(results) == 1
    assert results[0].destination.suffix == ".webp"
