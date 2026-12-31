# Quy tắc Vận hành Content Creator Suite (Claude Code — Chuẩn Tiếng Việt)

Luôn tuân thủ quy trình 3 cổng duyệt (G1 → G2 → G3) tại [AGENTS.md](./AGENTS.md). Bắt đầu bằng `npm run -s next -- <ID>` và chỉ đọc các file lệnh liệt kê.
Các skill độc lập đã được nối tại `.claude/skills/` theo 7 bộ phận chuẩn hóa. Đầu ra cuối luôn là **script + voice over đúng vibe** (gói `ice-handoff-3`) bàn giao sang bộ Edit. Bản riêng đứng trước bản mẫu: trước khi đọc một file tham chiếu, kiểm tra `private/<cùng đường dẫn>`. Có thì đọc file đó thay cho file trong kho. File trong kho chỉ là bản mẫu chung. Khi người dùng bảo cập nhật bộ skill: chạy `npm run update`, không dùng `git pull`. Luôn giao tiếp, trình duyệt và viết nội dung bằng **Tiếng Việt tự nhiên**.
