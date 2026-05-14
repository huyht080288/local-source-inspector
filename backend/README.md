# Backend (Python)

## Phiên bản Python (bắt buộc đọc)

**LlamaIndex và `llama-index-vector-stores-qdrant` hiện chỉ hỗ trợ Python `< 3.14`.** Trên **Python 3.14**, `pip` sẽ bỏ qua hầu hết bản mới và báo lỗi kiểu *No matching distribution* hoặc chỉ thấy bản rất cũ (0.1.x).

- **Khuyến nghị:** [Python 3.12](https://www.python.org/downloads/) (hoặc 3.11 / 3.13), tạo `.venv` bằng **đúng** interpreter đó.

Ví dụ khi đã cài song song Python 3.12 (nên `deactivate` hoặc đóng terminal trước khi xóa thư mục `.venv` cũ):

```powershell
cd C:\D\Working\SourceTree\LC\local-source-inspector\backend
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python --version
python -m pip install -U pip
python -m pip install -r requirements.txt
```

## Virtual environment (`.venv`)

Nếu `python` trong PATH đã là 3.11–3.13:

```powershell
cd C:\D\Working\SourceTree\LC\local-source-inspector\backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -U pip
python -m pip install -r requirements.txt
```

Hoặc cài editable từ `pyproject.toml`:

```powershell
python -m pip install -e ".[dev]"
```

Thư mục **`.venv/`** không commit (đã liệt kê trong `../.gitignore`).

## Chunking (task 003)

- Tài liệu: [`../docs/Chunking.md`](../docs/Chunking.md).
- Module: `app.chunking` — `chunk_source_file`, `ChunkConfig`.
- Phụ thuộc thêm: `tree-sitter-language-pack` (khai báo trong `requirements.txt` / `pyproject.toml`).
- Xem nhanh: `python -m app.chunking --repo myrepo --layer be path\to\File.cs` (chạy từ thư mục `backend/`).

## Biến môi trường

- Sao chép `.env.example` → `.env` (hoặc dùng `.env` dev đã tạo).
- Chạy indexer/API từ **`local-source-inspector/`** (cha của `data/`) để `QDRANT_STORAGE_PATH=./data/qdrant/storage` đúng.

## Ollama & Qdrant

Ollama và Qdrant phải chạy local trước khi test client (xem `../projectmng/tasks/001.md`).
