# Tiến độ tổng — AI Local Source Code Inspector

Nguồn yêu cầu: [`docs/Requirement.md`](../docs/Requirement.md).

**Stack đã chốt (repo LC)** — các task triển khai theo hướng này (khác SRS gốc “LlamaIndex hoặc LangChain”): LlamaIndex, Vue, Qdrant local, persist `local-source-inspector/data/qdrant/storage`, MCP v1 (đọc codebase + RAG có filter), FastAPI / FastMCP. Chi tiết: `.cursor/skills/local-source-code-inspector/SKILL.md` (nếu có trong workspace).

## Quy ước cột trạng thái

| Ký hiệu | Ý nghĩa |
|--------|---------|
| ⬜ | Chưa bắt đầu |
| 🔄 | Đang làm |
| ✅ | Đã xong |

Cập nhật cột **Trạng thái** và **Ghi chú** mỗi khi có tiến độ; chi tiết công việc nằm trong file `tasks/XXX.md` tương ứng.

## Bảng task (Giai đoạn 1 — Ngữ cảnh & chỉ mục)

| ID | Trạng thái | Tóm tắt | File |
|----|------------|---------|------|
| 001 | ✅ | Môi trường dev: Python 3.12 venv, deps, `.env`, Ollama + Qdrant local OK | [tasks/001.md](tasks/001.md) |
| 002 | ✅ | `sources.yaml`: path/repo/layer/description + exclude; `docs/SourceRoots.md`; chứng minh indexer → task 006 | [tasks/002.md](tasks/002.md) |
| 003 | ✅ | Chunking đa ngôn ngữ: `app.chunking` + `docs/Chunking.md`; structure (`tree_sitter_language_pack`) + gap/fallback; nối job → task 006 | [tasks/003.md](tasks/003.md) |
| 004 | ⬜ | Pipeline embedding qua Ollama | [tasks/004.md](tasks/004.md) |
| 005 | ⬜ | Qdrant: collection, persist, metadata payload | [tasks/005.md](tasks/005.md) |
| 006 | ⬜ | Job index full / incremental + logging | [tasks/006.md](tasks/006.md) |
| 007 | ⬜ | MCP v1 — công cụ đọc / duyệt codebase | [tasks/007.md](tasks/007.md) |
| 008 | ⬜ | MCP v1 — tool RAG (query + filter) | [tasks/008.md](tasks/008.md) |
| 009 | ⬜ | Phân tích liên thành phần (API ↔ FE ↔ DB) | [tasks/009.md](tasks/009.md) |

## Bảng task (Giai đoạn 2 — Giao diện & kỹ năng)

| ID | Trạng thái | Tóm tắt | File |
|----|------------|---------|------|
| 010 | ⬜ | FastAPI: API chat + tích hợp Ollama + retriever | [tasks/010.md](tasks/010.md) |
| 011 | ⬜ | Vue: khung chat, gọi backend | [tasks/011.md](tasks/011.md) |
| 012 | ⬜ | Vue: output (markdown, highlight, tham chiếu file) | [tasks/012.md](tasks/012.md) |
| 013 | ⬜ | Nghiệp vụ “Giải thích mã” | [tasks/013.md](tasks/013.md) |
| 014 | ⬜ | Nghiệp vụ “Kiểm tra đồng bộ” | [tasks/014.md](tasks/014.md) |
| 015 | ⬜ | Nghiệp vụ “Hỗ trợ debug” | [tasks/015.md](tasks/015.md) |
| 016 | ⬜ | MCP mở rộng (pytest, SQL Server) — sau v1 | [tasks/016.md](tasks/016.md) |

## Bảng task (Bảo mật, hiệu năng, QA, tài liệu)

| ID | Trạng thái | Tóm tắt | File |
|----|------------|---------|------|
| 017 | ⬜ | Bảo mật offline, không egress mã nguồn | [tasks/017.md](tasks/017.md) |
| 018 | ⬜ | Dẫn chứng file/dòng trong API & UI | [tasks/018.md](tasks/018.md) |
| 019 | ⬜ | Hiệu năng index & truy vấn | [tasks/019.md](tasks/019.md) |
| 020 | ⬜ | Kiểm thử tích hợp & tài liệu vận hành | [tasks/020.md](tasks/020.md) |

## Số task dự phòng (021–999)

Thêm file `tasks/021.md`, … khi phát sinh việc mới; cập nhật bảng trên hoặc thêm mục “Wave 2” trong file này.

## Nhật ký ngắn (tuỳ chọn)

| Ngày | Thay đổi |
|------|----------|
| 2026-05-14 | Task 001 ✅ — Agent verify: `backend/.venv` Python 3.12.0; deps llama-index + qdrant + ollama embed; `.env` đủ biến; `data/qdrant/storage` tồn tại; `GET http://127.0.0.1:6333/` và `GET http://127.0.0.1:11434/api/tags` trả 200. |
| 2026-05-14 | Task 002 ✅ — `config/sources.yaml`: `source_roots` (path, repo, layer, description), `index_exclude_*`, Qdrant/Ollama; `docs/SourceRoots.md`. `Test-Path` trên máy dev; chứng minh exclude khi indexer → task 006. |
| 2026-05-14 | Task 003 ✅ — `backend/app/chunking/`, `docs/Chunking.md`, `tree-sitter-language-pack`; CLI `python -m app.chunking`; nối indexer task 006. |
| 2026-05-14 | Task 003 — Nghiệm thu subset đóng: review CLI trên `Login.vb` (CP932), `Program.cs` (UTF-8 BOM), `ServerSyncService.kt` (Kotlin); bảng *Bản ghi review* trong `docs/Chunking.md`. |
