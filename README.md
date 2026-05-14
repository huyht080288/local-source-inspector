# Local Source Inspector (ứng dụng)

Thư mục này là **dự án riêng** (backend Python / MCP, frontend Vue) để index và hỏi đáp trên mã nguồn. Hai kho cần điều tra nằm **ngoài**, cùng cấp:

- `../console_01`
- `../mdmsolution_01`

## Cấu trúc

| Thư mục / file | Vai trò |
|----------------|---------|
| `config/sources.yaml` | `source_roots[]`: path + `layer` + `description` + `repo`; exclude; Qdrant/Ollama. |
| `config/sources.example.yaml` | Mẫu tối thiểu; `sources.yaml` là bản đầy đủ trong repo. |
| `backend/` | `pyproject.toml`, `requirements.txt`, `README.md` (venv), `.env` — FastAPI / LlamaIndex / Qdrant / MCP (khi có code). |
| `frontend/` | Vue — chat UI. |
| `docs/` | Tài liệu dự án; **`docs/SourceRoots.md`** — schema `source_roots` (path, layer, description) + gợi ý API/UI. |
| `projectmng/` | `PROGRESS.md` (tiến độ tổng) + `tasks/001.md` … (nội dung từng task) — xem `projectmng/README.md`. |

Dữ liệu vector Qdrant: **`data/qdrant/storage`** dưới `local-source-inspector/` (mount Docker host → container `/qdrant/storage`). Chỉ thư mục **`storage/`** được gitignore ở gốc LC; `data/qdrant/.gitkeep` giữ cấu trúc thư mục trong git.

## Việc tiếp theo (gợi ý)

1. Chỉnh `config/sources.yaml` (`source_roots`: path, layer, description, repo; exclude) hoặc `config/sources.local.yaml` — chi tiết `docs/SourceRoots.md`.
2. Trong `backend/`: tạo `.venv` và cài dependency theo `backend/README.md`.
3. Khởi tạo Vue trong `frontend/` (`npm create vue@latest` hoặc tương đương) khi sẵn sàng UI.
