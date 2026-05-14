# Quản lý tiến độ (`projectmng/`)

Hai **loại** nội dung (gọn cho dự án vừa và nhỏ — một bảng tổng + file chi tiết theo số task):

1. **`PROGRESS.md`** — tiến độ tổng: bảng task, trạng thái (⬜ / 🔄 / ✅), liên kết tới từng file task.
2. **`tasks/XXX.md`** — nội dung cần làm cho từng task, đánh số `001` … `999` (chỉ tạo file cho task thật sự có; số còn lại để dành).

**Ưu điểm:** một nơi nhìn toàn bộ tiến độ; mỗi task có ngữ cảnh đủ dài mà không làm `PROGRESS.md` phình to.

**Hạn chế:** nếu nhiều người cùng sửa một `PROGRESS.md`, dễ conflict — khi đó có thể tách sprint theo file `PROGRESS-2026-Q1.md` hoặc chuyển công cụ bảng (Linear, v.v.).

## Cách vận hành (ngắn)

1. Mở **`PROGRESS.md`** — xem bảng task, ID, trạng thái, link `tasks/XXX.md`.
2. Trước khi làm: đổi trạng thái task tương ứng thành 🔄 (nếu team dùng ký hiệu này).
3. Đọc **`tasks/XXX.md`** — mục tiêu, việc cần làm, tiêu chí xong.
4. Sau khi xong: đổi ⬜/🔄 → ✅ trong `PROGRESS.md`; tuỳ chọn ghi ngày / ghi chú cuối file task đó.

Yêu cầu gốc: [`docs/Requirement.md`](../docs/Requirement.md).
