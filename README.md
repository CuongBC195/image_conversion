# convert-duoi-img

> Công cụ CLI giúp đổi định dạng ảnh nhanh gọn. Viết bằng Python + Pillow + pillow-heif nên xử lý tốt cả ảnh HEIC/HEIF từ iPhone.

## 💡 Tính năng nổi bật

- Đổi định dạng cho một ảnh hoặc cả thư mục.
- Chế độ tương tác: hỏi đường dẫn (nhập tay hoặc kéo-thả từ Finder/Explorer) và cho chọn định dạng bằng số.
- Tùy chọn thư mục đầu ra, ghi đè file, lọc theo đuôi gốc, chạy đệ quy, đặt chất lượng cho JPEG/WEBP.
- Giữ lại EXIF khi có thể, tự chuyển RGBA → RGB cho JPEG/WEBP.

## 🚀 Cài đặt

Yêu cầu Python 3.9 trở lên.

```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

Muốn cài như gói toàn cục: `pip install .` rồi dùng lệnh `convert-duoi-img`.

## 🛠️ Sử dụng

### Chế độ tương tác (khuyên dùng)

```bash
python -m convert_duoi_img
# Bước 1: nhập đường dẫn ảnh (hoặc kéo-thả, dấu nháy sẽ tự được bỏ).
# Bước 2: chọn số tương ứng với định dạng đích (1: JPG, 2: PNG, 3: WEBP, ...).
```

### Chỉ định tham số trực tiếp

```bash
python -m convert_duoi_img ./photos --to webp --output dist --recursive --include png jpg
python -m convert_duoi_img ./single-image.heic --to jpg --overwrite --quality 90
```

Xem toàn bộ tùy chọn: `python -m convert_duoi_img --help`.

## 🧪 Phát triển & kiểm thử

```bash
pip install -e .[dev]
pytest
```

## 📄 Giấy phép

Phát hành theo giấy phép MIT (xem `LICENSE`).
