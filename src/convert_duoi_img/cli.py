"""Command-line interface for convert_duoi_img."""
from __future__ import annotations

import argparse
import sys
import shlex
from pathlib import Path
from typing import Sequence

from . import __version__
from .converter import ConversionError, bulk_convert

FORMAT_CHOICES: tuple[tuple[str, str], ...] = (
    ("jpg", "JPEG (ảnh chất lượng cao, phổ biến)"),
    ("png", "PNG (giữ nguyên chất lượng, hỗ trợ nền trong suốt)"),
    ("webp", "WEBP (tối ưu kích thước, vẫn giữ chất lượng tốt)"),
    ("bmp", "BMP (ảnh bitmap, ít nén)"),
    ("tiff", "TIFF (ảnh chất lượng cao, dùng trong in ấn)"),
    ("gif", "GIF (ảnh động hoặc bảng màu 256)"),
)


def _prompt_for_source(existing: Path | None) -> Path | None:
    if existing is not None:
        return existing
    try:
        raw = input("Nhập đường dẫn tới file/thư mục ảnh: ").strip()
    except EOFError:
        return None
    if not raw:
        return None
    normalized = raw.strip()
    if (normalized.startswith("'") and normalized.endswith("'")) or (
        normalized.startswith('"') and normalized.endswith('"')
    ):
        normalized = normalized[1:-1]

    try:
        parts = shlex.split(normalized)
    except ValueError:
        parts = [normalized]

    path_str = parts[0] if parts else normalized
    return Path(path_str)


def _prompt_for_extension(target_extension: str | None, *, detected_suffix: str | None) -> str | None:
    if target_extension:
        return target_extension

    detected_label = detected_suffix.lstrip(".").upper() if detected_suffix else "không xác định"
    print(f"Định dạng hiện tại: {detected_label}")
    print("Chọn định dạng muốn chuyển sang:")
    for idx, (ext, description) in enumerate(FORMAT_CHOICES, start=1):
        print(f"  {idx}. {ext.upper()} - {description}")
    print("  0. Khác (tự nhập đuôi)")

    while True:
        try:
            choice = input("Nhập số tương ứng (0 để tự nhập): ").strip()
        except EOFError:
            return None
        if not choice:
            continue
        if choice == "0":
            manual = input("Nhập đuôi mong muốn (ví dụ: jpg, png): ").strip()
            return manual or None
        if choice.isdigit():
            idx = int(choice) - 1
            if 0 <= idx < len(FORMAT_CHOICES):
                return FORMAT_CHOICES[idx][0]
        print("Lựa chọn không hợp lệ, vui lòng thử lại.")


def parse_args(argv: Sequence[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        prog="convert-duoi-img",
        description="Convert images to a different file extension.",
    )
    parser.add_argument(
        "source",
        type=Path,
        nargs="?",
        help="File or directory containing images to convert.",
    )
    parser.add_argument(
        "--to",
        metavar="EXT",
        help="Target extension (e.g. jpg, png, webp). If omitted, you will be prompted interactively.",
    )
    parser.add_argument(
        "--output",
        type=Path,
        help="Optional output directory. Defaults to the source location.",
    )
    parser.add_argument(
        "--include",
        nargs="*",
        metavar="EXT",
        help="Optional list of source extensions to include (defaults to common image types).",
    )
    parser.add_argument(
        "--recursive",
        action="store_true",
        help="Recurse into subdirectories when source is a directory.",
    )
    parser.add_argument(
        "--overwrite",
        action="store_true",
        help="Overwrite files if the destination already exists.",
    )
    parser.add_argument(
        "--quality",
        type=int,
        help="Quality setting (1-100) for lossy formats like JPEG/WEBP.",
    )
    parser.add_argument(
        "--version",
        action="version",
        version=f"convert-duoi-img {__version__}",
    )
    return parser.parse_args(argv)


def main(argv: Sequence[str] | None = None) -> int:
    args = parse_args(sys.argv[1:] if argv is None else argv)

    source = _prompt_for_source(args.source)
    if source is None:
        print("Chưa cung cấp đường dẫn nguồn.", file=sys.stderr)
        return 2
    source = source.expanduser()

    detected_suffix = source.suffix.lower() if source.is_file() else None

    target_extension = _prompt_for_extension(args.to, detected_suffix=detected_suffix)
    if not target_extension:
        print("Chưa lựa chọn định dạng đầu ra.", file=sys.stderr)
        return 2

    quality = args.quality
    if quality is not None and not (1 <= quality <= 100):
        print("Quality must be between 1 and 100.", file=sys.stderr)
        return 2

    try:
        output_dir = args.output.expanduser() if args.output else None
        results = bulk_convert(
            source,
            output_extension=target_extension,
            output_dir=output_dir,
            recursive=args.recursive,
            overwrite=args.overwrite,
            include_extensions=args.include,
            quality=quality,
        )
    except (FileNotFoundError, ConversionError, ValueError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    successes = [r for r in results if r.succeeded]
    failures = [r for r in results if not r.succeeded]

    for result in successes:
        print(f"Converted {result.source} -> {result.destination}")

    for result in failures:
        print(f"Failed {result.source}: {result.error}", file=sys.stderr)

    if failures:
        return 1
    if not results:
        print("No matching images found.")
        return 3
    return 0


if __name__ == "__main__":  # pragma: no cover
    sys.exit(main())
