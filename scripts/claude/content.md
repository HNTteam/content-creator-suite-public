---
description: Gọi bộ Content (Content Creator) để tìm chủ đề, viết hook, kịch bản và voice over
argument-hint: "[việc cần làm, vd: săn tin 48h, hoặc viết tập về giá cà phê]"
---

Vận hành bộ Content cho yêu cầu sau: $ARGUMENTS

Thư mục bộ: `{{suite}}` (tính từ thư mục gốc workspace). Mọi đường dẫn trong tài liệu của bộ này tính từ thư mục đó. Chạy lệnh dạng `npm --prefix "{{suite}}" run <lệnh> -- <tham số>`.

Skill của bộ này không nằm trong danh sách skill của workspace gốc. Đừng gọi qua công cụ Skill; đọc thẳng file `{{suite}}/<bộ phận>/<skill>/SKILL.md`.

1. Chạy `npm --prefix "{{suite}}" run -s next -- <ID>` (tập mới thì bỏ ID). Làm đúng bước lệnh in ra, chỉ đọc các file lệnh liệt kê, mỗi file một lần. Qua cổng thì chạy lại với `--gon`. Không đọc cả MASTER_PROMPT_VI.md hay SYSTEM_GUIDE_VI.md.
2. Lệnh trên đã tính bản riêng trong `private/`. Tự mở file tham chiếu khác thì kiểm tra `{{suite}}/private/<cùng đường dẫn>` trước. Trả lời ngắn, nhưng script và lời đọc luôn trình đủ.
3. Yêu cầu để trống: hỏi bằng nút `Săn tin 48h (Đề xuất)` | `Đã có chủ đề/brief` | `Clone video mẫu` | `Sửa bản nháp có sẵn`.
4. Yêu cầu đã rõ thì không hỏi lại điều đã nói. Chỉ hỏi gộp bằng nút phần còn thiếu: hướng nội dung, vibe, thời lượng và giọng. Tập đã có thì làm tiếp cổng đang dở.
5. Dừng bằng nút ở từng cổng G1, G2, G3. Không tự duyệt thay. Chỉ `export` và `handoff` sang bộ Edit sau khi người dùng duyệt G3.

Bàn giao xong, nhắc người dùng gõ `/edit` kèm tên dự án để dựng. Yêu cầu là dựng hoặc render video thì làm theo `.claude/commands/edit.md`.
