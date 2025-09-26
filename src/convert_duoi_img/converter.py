"""Core conversion utilities for convert_duoi_img."""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Iterable, Iterator, Optional

from PIL import Image

try:  # pragma: no cover - registration has no observable effect in tests without HEIC
    from pillow_heif import register_heif_opener

    register_heif_opener()
except ImportError:  # pragma: no cover - optional dependency fallback
    register_heif_opener = None

SUPPORTED_EXTENSIONS = {
    ".jpg",
    ".jpeg",
    ".png",
    ".webp",
    ".bmp",
    ".tiff",
    ".tif",
    ".gif",
    ".heic",
    ".heif",
}


class ConversionError(RuntimeError):
    """Raised when a file cannot be converted."""


@dataclass(frozen=True)
class ConversionResult:
    """Summary of a converted file."""

    source: Path
    destination: Path
    succeeded: bool
    error: Optional[Exception] = None


def _normalize_extension(ext: str) -> str:
    ext = ext.lower().strip()
    if not ext.startswith("."):
        ext = f".{ext}"
    return ext


def _target_format_from_extension(ext: str) -> str:
    ext = _normalize_extension(ext)
    # Pillow expects uppercase format names without the dot
    mapping = {
        ".jpg": "JPEG",
        ".jpeg": "JPEG",
        ".png": "PNG",
        ".webp": "WEBP",
        ".bmp": "BMP",
        ".tif": "TIFF",
        ".tiff": "TIFF",
        ".gif": "GIF",
        ".heic": "HEIC",
        ".heif": "HEIF",
    }
    if ext not in mapping:
        raise ValueError(f"Unsupported output extension: {ext}")
    return mapping[ext]


def _should_convert(path: Path, include_extensions: Optional[Iterable[str]]) -> bool:
    if include_extensions is None:
        return path.suffix.lower() in SUPPORTED_EXTENSIONS
    normalized = {_normalize_extension(ext) for ext in include_extensions}
    return path.suffix.lower() in normalized


def iter_images(source: Path, recursive: bool, include_extensions: Optional[Iterable[str]] = None) -> Iterator[Path]:
    """Yield image file paths from a source file or directory."""
    source = source.expanduser().resolve()
    if not source.exists():
        raise FileNotFoundError(f"Source not found: {source}")

    if source.is_file():
        if not _should_convert(source, include_extensions):
            raise ConversionError(f"Source file is not a supported image: {source}")
        yield source
        return

    if recursive:
        candidates = source.rglob("*")
    else:
        candidates = source.glob("*")

    for path in candidates:
        if path.is_file() and _should_convert(path, include_extensions):
            yield path


def convert_image(
    source: Path,
    destination: Path,
    *,
    format_extension: Optional[str] = None,
    overwrite: bool = False,
    quality: Optional[int] = None,
) -> ConversionResult:
    """Convert a single image to the destination path."""
    try:
        src = source.expanduser().resolve()
        dest = destination.expanduser().resolve()

        if not src.exists():
            raise FileNotFoundError(f"Source file not found: {src}")
        if dest.exists() and not overwrite:
            raise FileExistsError(f"Destination file already exists: {dest}")

        if format_extension is None:
            format_extension = dest.suffix
        else:
            format_extension = _normalize_extension(format_extension)
            dest = dest.with_suffix(format_extension)

        target_format = _target_format_from_extension(format_extension)

        with Image.open(src) as img:
            save_kwargs = {}
            if quality is not None and target_format in {"JPEG", "WEBP"}:
                save_kwargs["quality"] = quality
            if target_format in {"JPEG", "WEBP"} and img.mode in ("RGBA", "LA"):
                img = img.convert("RGB")
            exif = img.getexif() if hasattr(img, "getexif") else None
            if exif:
                save_kwargs["exif"] = exif
            dest.parent.mkdir(parents=True, exist_ok=True)
            img.save(dest, format=target_format, **save_kwargs)

        return ConversionResult(source=src, destination=dest, succeeded=True)
    except Exception as exc:  # pragma: no cover - captured in result
        return ConversionResult(source=source, destination=destination, succeeded=False, error=exc)


def bulk_convert(
    source: Path,
    *,
    output_extension: str,
    output_dir: Optional[Path] = None,
    recursive: bool = False,
    overwrite: bool = False,
    include_extensions: Optional[Iterable[str]] = None,
    quality: Optional[int] = None,
) -> list[ConversionResult]:
    """Convert images under ``source`` to the given extension."""
    images = list(iter_images(source, recursive, include_extensions))
    results: list[ConversionResult] = []
    for image_path in images:
        if output_dir:
            relative = image_path.relative_to(source if source.is_dir() else image_path.parent)
            dest_dir = (output_dir / relative.parent) if source.is_dir() else output_dir
        else:
            dest_dir = image_path.parent
        dest_path = dest_dir / f"{image_path.stem}{_normalize_extension(output_extension)}"
        result = convert_image(
            image_path,
            dest_path,
            format_extension=output_extension,
            overwrite=overwrite,
            quality=quality,
        )
        results.append(result)
    return results
