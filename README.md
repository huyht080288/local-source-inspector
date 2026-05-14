# Local Source Inspector (ứng dụng)

Thư mục này là **dự án riêng** (backend Python / MCP, frontend Vue) để index và hỏi đáp trên mã nguồn. Hai kho cần điều tra nằm **ngoài**, cùng cấp:

- `../console_01`
- `../mdmsolution_01`

## Cấu trúc

| Thư mục / file | Vai trò |
|----------------|---------|
| `config/sources.example.yaml` | Mẫu danh sách gốc nguồn + Qdrant/Ollama. Sao chép thành `config/sources.yaml`. |
| `backend/` | FastAPI, LlamaIndex indexer, client Qdrant, FastMCP (v1: đọc file + RAG có filter). |
| `frontend/` | Vue — chat UI. |
| `docs/` | Tài liệu dự án (SRS, kiến trúc, hướng dẫn vận hành, quy ước index/MCP, …). |
| `projectmng/` | `PROGRESS.md` (tiến độ tổng) + `tasks/001.md` … (nội dung từng task) — xem `projectmng/README.md`. |

Dữ liệu vector Qdrant: **`data/qdrant/storage`** dưới `local-source-inspector/` (mount Docker host → container `/qdrant/storage`). Chỉ thư mục **`storage/`** được gitignore ở gốc LC; `data/qdrant/.gitkeep` giữ cấu trúc thư mục trong git.

## Việc tiếp theo (gợi ý)

1. Sao chép `config/sources.example.yaml` → `config/sources.yaml` và bổ sung quy tắc `layer` (fe/be/db/shared) theo convention team.
2. Thêm `pyproject.toml` / `requirements.txt` trong `backend/` khi khởi tạo code.
3. Khởi tạo Vue trong `frontend/` (`npm create vue@latest` hoặc tương đương) khi sẵn sàng UI.
