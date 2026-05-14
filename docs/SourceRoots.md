# Cấu hình gốc mã nguồn (`source_roots`)

Mỗi kho cần index được khai báo một dòng cấu hình với **đường dẫn**, **layer**, **mô tả** — khớp nhu cầu: ví dụ  
`C:\D\Working\SourceTree\console_01` + `fe` + *Source Console application for ITAdmin*.

## File

| File | Vai trò |
|------|---------|
| `config/sources.yaml` | Cấu hình chung trong repo (có thể dùng path tương đối hoặc tuyệt đối). |
| `config/sources.local.yaml` | Override chỉ trên máy bạn (gitignore); merge khi indexer chạy. |

## Schema một root (`source_roots[]`)

| Trường | Bắt buộc | Ý nghĩa |
|--------|----------|---------|
| `path` | Có | Đường dẫn thư mục gốc: `../console_01` (tính từ `local-source-inspector/`) hoặc `C:/path/to/repo` (dùng `/` hoặc `\\` trong YAML). |
| `repo` | Có | Id ngắn (slug) — ghi vào metadata vector (`repo`) để filter RAG/MCP. |
| `layer` | Có | `fe` \| `be` \| `db` \| `shared` — ghi metadata `layer`. |
| `description` | Khuyến nghị | Chuỗi mô tả cho UI (tooltip, danh sách nguồn) và có thể đưa vào prompt hệ thống. |

## Giao diện (Vue) — hướng triển khai sau

1. **Đọc** `GET /api/config/source-roots` (backend đọc YAML → JSON).  
2. **Form**: bảng các dòng — cột Path (folder picker), Layer (select), Description (textarea), Repo id (auto từ tên thư mục hoặc chỉnh tay).  
3. **Lưu**: `PUT` cùng schema → backend ghi lại `sources.yaml` hoặc chỉ `sources.local.yaml` (an toàn hơn trên máy dev).  
4. **Validate**: path tồn tại; `layer` thuộc tập cho phép; `repo` duy nhất.

Indexer (task 006) và MCP v1 dùng chung schema này.
