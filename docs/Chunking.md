# Chunking pipeline (task 003)

## Mục tiêu

Chia mã theo **cấu trúc** (symbol / block) khi có thể; **đa ngôn ngữ** theo phần mở rộng file; luôn có **fallback** (cắt theo dòng + giới hạn ký tự) cho extension chưa map hoặc khi parser không trả cấu trúc.

## Thư viện

- **`tree_sitter_language_pack`** — `process()` trả cây `structure` (Class, Method, …) với `span` byte-accurate trong UTF-8. Không dùng `CodeSplitter` của LlamaIndex với parser mặc định vì xung đột kiểu `Parser` giữa `tree-sitter` Python và binding Rust của language pack trên một số phiên bản.
- **`llama_index.core.node_parser.SentenceSplitter`** — `separator="\n"`, `chunk_size` / `chunk_overlap` từ `ChunkConfig`: dùng cho **fallback toàn file**, **lấp khoảng trống** giữa các span cấu trúc, và **chia nhỏ** block vượt `max_chars`.

## API Python (`backend/app/chunking/`)

| Hàm / lớp | Vai trò |
|-----------|---------|
| `ChunkConfig` | `max_chars` (mặc định 4000), `chunk_overlap` (120). |
| `chunk_source_file(path, repo=..., layer=..., config=?)` | Đọc UTF-8 (`errors=replace`), trả `list[TextNode]`. |
| `chunk_source_text(text, path, repo=..., layer=..., config=?)` | Giống trên nhưng dùng nội dung đã load (task 006 có thể cache / filter trước). |

Metadata mỗi `TextNode` (tối thiểu cho task 005): `file_path`, `repo`, `layer`, `language` (suffix), `process_language` (id cho language pack, nếu có), `start_line`, `end_line` (1-based), `start_byte`, `end_byte`, `chunk_strategy` (`structure` \| `gap_fill` \| `fallback_full`), tùy chọn `symbol`, `structure_kind`. Khi đọc từ đĩa qua `chunk_source_file`, thêm `source_encoding` (codec đã chọn, ví dụ `cp932` cho VB Shift-JIS).

**Encoding:** `chunk_source_file` dùng `app/chunking/encoding.read_source_text` — thử theo thứ tự UTF-8 (strict) → **CP932** (tiếng Nhật / Windows) → CP1252 → Latin-1; file có BOM UTF-8 / UTF-16 được xử lý trước. Tránh đọc `.vb` bằng UTF-8 + `replace` (dễ thành chuỗi lỗi kiểu ``).

## Bảng extension → `process_language`

Nguồn chân lý: `backend/app/chunking/config.py` — `EXTENSION_TO_PROCESS_LANGUAGE`.

| Nhóm | Extension → id |
|------|----------------|
| Python | `.py` → `python` |
| .NET | `.cs`, `.csx` → `csharp`; `.vb` → `vb` |
| JVM | `.java` → `java`; `.kt`, `.kts` → `kotlin` |
| JS/TS | `.ts`, `.mts`, `.cts` → `typescript`; `.tsx` → `tsx`; `.js`, `.jsx`, `.mjs`, `.cjs` → `javascript` |
| Khác | `.vue` → `vue`; `.sql` → `sql`; `.rs` → `rust`; `.go` → `go`; `.cpp`/`.cc`/… → `cpp`; `.c`, `.h` → `c` |
| Không map | `None` → chỉ fallback |

Thêm ngôn ngữ: thêm một dòng vào dict + cập nhật bảng này + (khi chạy thử) xác nhận `tree_sitter_language_pack.has_language(id)`.

## Luồng xử lý

1. Suy `process_language` từ `path.suffix`.
2. Nếu có id: `structure_raw_chunks` — DFS **lá** cây structure (cha có con thì chỉ xuống con, tránh trùng Class + Method).
3. Nếu không có chunk nào → **fallback_full** trên toàn file.
4. Ngược lại: mỗi chunk structure; nếu dài hơn `max_chars` → `SentenceSplitter` **trong** span (byte map lại file gốc).
5. **gap_fill**: vùng byte chưa được span nào phủ → `SentenceSplitter` trên từng gap (ví dụ phần `Imports` / khai báo đầu file VB mà parser chỉ trả `Method`).

## CLI xem nhanh

Từ thư mục `local-source-inspector/backend/`:

```powershell
python -m app.chunking --repo console_01 --layer fe ..\..\path\to\Sample.vb --limit 8
python -m app.chunking --repo mdmsolution_01 --layer be path\to\Service.cs --json --limit 20
```

**PowerShell:** không dùng ký tự `<` `>` trong lệnh (shell coi là redirection). Các chỗ kiểu `fe|be|db|shared` trong tài liệu chỉ là *gợi ý giá trị* — chọn **một** giá trị, ví dụ `--layer fe`. Cú pháp `[--limit N]` nghĩa là *tuỳ chọn*: khi chạy thật thì bỏ `[]`, ví dụ `--limit 20`.

Ví dụ một dòng đủ tham số (đường dẫn chỉnh theo máy bạn):

```powershell
python -m app.chunking --repo console_01 --layer fe "C:\D\Working\SourceTree\console_01\MDMController\Forms\AccessRightsSettings.vb" --limit 20
```

## Đánh giá / subset đa ngôn ngữ (nghiệm thu)

| File / loại | Kết quả mong đợi |
|-------------|------------------|
| `.py` (vd. `app/chunking/pipeline.py`) | Nhiều chunk `structure` theo hàm; phần import đầu file thường là `gap_fill`. |
| `.vb` | Method/Property tách riêng; phần `Module`/`Class` ngoài span có thể nằm `gap_fill`. |
| `.cs` / `.java` / `.kt` | Class → Method lá; cần review thủ công trên repo thật. |
| Extension lạ / `.md` | `fallback_full`. |

Ghi chú: chạy CLI trên **file thật** trong `console_01` / `mdmsolution_01` (máy dev) để đóng tiêu chí review thủ công task 003.

## Checklist: review thủ công (đóng tiêu chí task 003)

Tiêu chí trong `tasks/003.md`: subset **đa ngôn ngữ** trên repo thật, **review thủ công** ranh giới chunk hợp lý, và **ghi nhận** đường dẫn file đã xem (ở đây hoặc trong bảng đánh giá `tasks/003.md`).

### Bước 1 — Chuẩn bị

1. `cd` tới `local-source-inspector/backend/`, venv đã cài, `pip install -r requirements.txt`.
2. `python -c "import tree_sitter_language_pack as tsp; print(tsp.has_language('vb'), tsp.has_language('csharp'))"` → cả hai `True`.

### Bước 2 — Chọn file (tối thiểu theo task)

| # | Nhóm | Yêu cầu | Gợi ý |
|---|------|---------|--------|
| A | **VB.NET** | ≥ 1 file `.vb` có nhiều `Sub`/`Function` hoặc form lớn | Ví dụ form trong `console_01\...\*.vb` |
| B | **C#** | ≥ 1 file `.cs` | Service / controller trong `mdmsolution_01` hoặc solution C# |
| C | **Một trong** JVM / TS / SQL | ≥ 1 file `.java` **hoặc** `.kt` **hoặc** `.ts` **hoặc** `.sql` — *chọn nhóm repo bạn thực sự có* | Nếu không có JVM, dùng `.ts` hoặc `.sql` vẫn đủ ý “đa ngôn ngữ” |

Nên có **một file nhỏ** và **một file dài** (nhiều method) cho mỗi loại nếu có thời gian; tối thiểu vẫn là **một file mỗi hàng A/B/C**.

### Bước 3 — Chạy CLI (PowerShell)

Mỗi file chạy một lệnh (điền đường dẫn tuyệt đối; `--repo` nên khớp `sources.yaml`; `--layer` một giá trị: `fe` \| `be` \| `db` \| `shared`):

```powershell
cd c:\D\Working\SourceTree\LC\local-source-inspector\backend
python -m app.chunking --repo console_01 --layer fe "C:\path\to\file.vb" --limit 30
python -m app.chunking --repo mdmsolution_01 --layer be "C:\path\to\file.cs" --json --limit 40
```

Lưu output (tuỳ chọn): `... > chunk-review-vb.txt`.

### Bước 4 — Tiêu chí pass / fail khi đọc output

Với **mỗi** file đã chọn, trả lời **Có/Không** (ghi vào cột “Kết luận” bên dưới):

1. **Có chunk `structure`** (hoặc toàn `gap_fill`/`fallback_full` nhưng có lý do rõ — ví dụ file quá đặc thù)? Nếu toàn `fallback_full` với `.vb`/`.cs` → cần xem lại encoding / nội dung / extension.
2. **Không** thấy pattern lỗi rõ: một chunk `structure` **cắt đôi** giữa thân một `Sub`/`Function`/`Method` (mất `End Sub` khỏi chunk cùng nhóm) **trừ khi** block đã được **chia nhỏ** có chồng lấn có chủ đích (oversized) — khi đó kiểm tra metadata dòng có liên tục.
3. **`gap_fill`** ở đầu file (imports / attributes) — **chấp nhận** nếu phần còn lại vẫn có `structure` theo method.
4. `total_chunks` > 0 và không lỗi traceback.

### Bước 5 — Ghi nhận (bắt buộc để “Đạt” trong task)

1. Điền bảng **Bản ghi review** dưới đây (đường dẫn đầy đủ, ngày, người hoặc “local”, kết luận **Đạt** / **Cần chỉnh**).
2. Trong `projectmng/tasks/003.md`, sửa dòng bảng *Review thủ công…* từ **Người làm** → **Đạt** và có thể thêm một dòng: “Đã review theo `docs/Chunking.md` — Bản ghi review — ngày …”.

### Bảng — Bản ghi review (đã điền — nghiệm thu task 003)

| Ngày | File (đường dẫn đầy đủ) | Repo / layer (CLI) | Kết luận | Ghi chú ngắn |
|------|-------------------------|--------------------|----------|---------------|
| 2026-05-14 | `C:\D\Working\SourceTree\console_01\MDMController\Forms\Login.vb` | `console_01` / `fe` | **Đạt** | `source_encoding=cp932`, `total_chunks=52`, `--max-chars 1500`; structure + gap_fill `#Region` |
| 2026-05-14 | `C:\D\Working\SourceTree\mdmsolution_01\MDMService\MDMFeedbackCheck\Program.cs` | `mdmsolution_01` / `be` | **Đạt** | `utf-8-sig`, `total_chunks=10`; method-level structure |
| 2026-05-14 | `C:\D\Working\SourceTree\aeagent_01\AEManager\app\src\main\java\jp\co\isb\mdm\ae\manager\service\ServerSyncService.kt` | `aeagent_01` / `fe` | **Đạt** | Kotlin/JVM; UTF-8; `total_chunks=5` với `--max-chars 1500` (class subsplit) |

---

## Tham chiếu

- `projectmng/tasks/003.md`
- `docs/Requirement.md` — Giai đoạn 1, Chunking
