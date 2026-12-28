# Quy tắc Vận hành Hệ thống Content Creator Suite (HCT-ICE — Chuẩn Tiếng Việt)

> File này được tự động sinh bởi `install.mjs` theo đúng vị trí cài đặt thực tế của workspace hiện tại.
> Chuyển thư mục đi đâu cũng dùng được: lệnh `npm run ice` tự nối lại đường dẫn khi thấy vị trí đã đổi. Máy mới thì chạy `install.cmd` (Windows) hoặc `install.sh` một lần để tự cài phần còn thiếu.

- **Sổ tay vận hành chi tiết 7 bộ phận & 3 cổng duyệt:** `SYSTEM_GUIDE_VI.md`
- **Master Prompt khởi chạy nhanh công việc:** `MASTER_PROMPT_VI.md`
- **Ngôn ngữ thống nhất:** AI Agent luôn giao tiếp, phân tích, viết kịch bản và trình duyệt bằng **Tiếng Việt tự nhiên (Human-First Vietnamese)** — giữ nguyên tên kỹ thuật, ID (`T01`, `H01`, `VB01`), lệnh CLI và đường dẫn file.
- **Giao diện hỏi–đáp dạng Click chuột (Bắt buộc):** Mọi điểm dừng ở 3 cổng duyệt (**G1 Chọn đề tài**, **G2 Chọn hướng kể & Hook**, **G3 Duyệt script + voice over**) bắt buộc dùng công cụ lựa chọn click chuột (`ask_question` / `AskUserQuestion`) đặt phương án khuyến nghị lên đầu.
- **Bản riêng đứng trước bản mẫu:** trước khi đọc một file tham chiếu, kiểm tra `private/<cùng đường dẫn>`. Có thì đọc file đó thay cho file trong kho. File trong kho chỉ là bản mẫu chung.
- **Đầu ra cuối:** script + voice over đúng vibe (`deliverable: script-vo`, gói `ice-handoff-3`) bàn giao vào `00-intake/script/` của dự án trong bộ Edit (`../video-skills-suite`). Lệnh của bộ Edit gọi qua `npm run edit -- <lệnh>`. Bản dựng chi tiết camera/cast chỉ khi người dùng yêu cầu.
- **Tự học:** `feedback` nguyên văn → `learn-suggest` → `lesson confirm` (tự ghi luật vào SKILL.md) → `golden` cho bản mẫu chuẩn.
- **Tự động cập nhật Skill từ GitHub:** Khi cài đặt (`node install.mjs`) và mỗi lần chạy CLI (`npm run ice`), hệ thống tự kiểm tra 14 nguồn skill GitHub trong `sources.registry.json` và tự cập nhật nếu có commit mới (cooldown 60 phút, tự dùng bản snapshot local nếu mất mạng; thêm `--offline` để bỏ qua).

## Bản đồ 7 Bộ phận Modular (41 Skill)

- `00-orchestrator`: Điều phối trung tâm (`content-pipeline-router`) & Smart Guided Workflow (`ice-guided-workflow`)
- `01-research-and-strategy`: Trend Radar G1, Deep Research Evidence-First + Marketing & Social Research (GitHub)
- `02-hooks-and-creative`: Creative Direction G2 (Hook, 15 Format, 10 Voice) + Social Hooks & Story/Dialogue/Humor (GitHub)
- `03-vietnamese-writing-humanize`: Viết Human-First Tiếng Việt + 11 skill khử mùi AI / văn dịch tiếng Việt (GitHub)
- `04-spoken-and-production-script`: Script + Voice Over G3 (`script-vo`) + Spoken Script & Video Scriptwriter (GitHub)
- `05-qa-and-editorial-memory`: Kiểm duyệt 12 Hard Gates / Rubric 100 (`ice-editorial-qa`) & Học Biên tập Thích ứng V1.0.3 (`ice-editorial-memory`)
- `06-handoff-and-efficiency`: Xuất gói `ice-handoff-3` và `handoff` vào `../video-skills-suite` + `caveman-compress` (chỉ dùng nội bộ, cấm nén kịch bản)

## Quy trình Bắt buộc (3 Cổng Duyệt G1 → G2 → G3)

1. Luôn khởi động từ `00-orchestrator/content-pipeline-router/SKILL.md` và `00-orchestrator/ice-guided-workflow/SKILL.md`.
2. **Không nạp toàn bộ 41 skill cùng lúc** — chỉ nạp các skill thuộc đúng công đoạn đang chạy theo `pipeline.config.json`.
3. Lưu toàn bộ trạng thái vào `ice-workspace/` qua `npm run ice -- <command>` (không sửa file engine để lưu dữ liệu tập).
4. Ghi nguyên văn phản hồi user bằng `feedback` trước khi `reopen`; gọi `learn-context` đúng `--vibe` trước mỗi cổng duyệt.
5. Chỉ gọi `export` và `handoff <ID> --project <du-an>` sau khi G3 đã được người dùng duyệt (`APPROVED_SCRIPT_ONLY`). Không tự chạy render hoặc xuất bản.
6. Chọn vibe ở G1 và viết VO theo `00-orchestrator/ice-guided-workflow/references/vibes.md`; đọc khối “Bài học bắt buộc” cuối mỗi SKILL.md.

## Lệnh Quản trị Nhanh

- Kiểm tra môi trường & danh sách skill: `npm run doctor`
- Chạy CLI ICE (có tự động sync GitHub): `npm run ice -- status <ID>`
- Xem 15 nguồn GitHub / Kiểm tra / Đồng bộ thủ công: `npm run skills:sources` · `npm run skills:check` · `npm run skills:sync`
- Chạy bộ kiểm thử đơn vị (unittest): `npm test`
