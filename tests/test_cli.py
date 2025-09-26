from pathlib import Path

from PIL import Image

from convert_duoi_img.cli import main


def make_image(path: Path) -> None:
    Image.new("RGB", (16, 16), (0, 255, 0)).save(path)


def test_cli_prompts_for_extension(monkeypatch, tmp_path):
    src = tmp_path / "photo.png"
    out_dir = tmp_path / "out"
    out_dir.mkdir()
    make_image(src)

    prompts: list[str] = []
    responses = iter(["1"])

    def fake_input(prompt: str) -> str:
        prompts.append(prompt)
        try:
            return next(responses)
        except StopIteration:  # pragma: no cover - defensive fallback
            return "1"

    monkeypatch.setattr("builtins.input", fake_input)

    exit_code = main([str(src), "--output", str(out_dir)])

    assert exit_code == 0
    assert prompts and "Nhập số tương ứng" in prompts[0]

    dest = out_dir / "photo.jpg"
    assert dest.exists()
    with Image.open(dest) as converted:
        assert converted.format == "JPEG"


def test_cli_prompts_for_source_and_extension(monkeypatch, tmp_path):
    src = tmp_path / "photo.png"
    make_image(src)

    prompts: list[str] = []
    responses = iter([str(src), "1"])

    def fake_input(prompt: str) -> str:
        prompts.append(prompt)
        try:
            return next(responses)
        except StopIteration:  # pragma: no cover - defensive fallback
            return "1"

    monkeypatch.setattr("builtins.input", fake_input)

    exit_code = main([])

    assert exit_code == 0
    assert prompts[0].startswith("Nhập đường dẫn")

    dest = src.with_suffix(".jpg")
    assert dest.exists()
    with Image.open(dest) as converted:
        assert converted.format == "JPEG"


def test_cli_accepts_quoted_source(monkeypatch, tmp_path):
    src = tmp_path / "quoted.png"
    make_image(src)

    quoted_input = [f"'{src}'", "1"]
    prompts: list[str] = []

    def fake_input(prompt: str) -> str:
        prompts.append(prompt)
        return quoted_input.pop(0)

    monkeypatch.setattr("builtins.input", fake_input)

    exit_code = main([])

    assert exit_code == 0
    dest = src.with_suffix(".jpg")
    assert dest.exists()
