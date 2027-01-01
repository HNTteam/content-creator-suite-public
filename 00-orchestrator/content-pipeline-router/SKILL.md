---
name: content-pipeline-router
description: Bộ điều phối trung tâm của Content Creator Suite (HCT-ICE V1.1). Kích hoạt đầu tiên với mọi yêu cầu tìm chủ đề, săn trend, nghiên cứu, hook, viết kịch bản hoặc voice over tiếng Việt, kể cả clone / viết lại script từ video mẫu (link TikTok, Reels, YouTube hoặc file). Đầu ra cuối luôn là script + voice over đúng vibe và hướng nội dung đã chọn, bàn giao sang bộ Edit (video-skills-suite).
---

# Bộ Điều Phối Trung Tâm — Content Creator Suite (`content-pipeline-router`)

> Tập đang làm dở thì không cần đọc file này: `npm run -s next -- <ID>` in đúng cổng, luật và file cần đọc.

## 0. Đích đến duy nhất
Mọi hướng làm việc kết thúc ở **một gói script + voice over** (`deliverable: "script-vo"`, schema `ice-handoff-3`) đã qua G3, đúng **vibe** (VB01–VB12) và **hướng nội dung** đã chọn, rồi đưa vào `00-intake/script/` của một dự án trong bộ Edit `video-skills-suite` (tự tìm vị trí; xem bằng `npm run edit`). Bộ Content **không** viết bản dựng camera/cast/asset; phần hình, nhạc, SFX, phụ đề, render là việc của bộ Edit. Chỉ làm bản dựng chi tiết (`production`, `ice-production-1`) khi người dùng yêu cầu rõ.

## 1. Nguyên tắc vận hành bắt buộc
- **Tiếng Việt tự nhiên** khi trao đổi, trình duyệt và viết; giữ nguyên ID (`T01`, `H01`, `VB01`), lệnh CLI, đường dẫn.
- **Hỏi bằng nút bấm** (`ask_question` / `AskUserQuestion`) ở mọi điểm chọn: hướng nội dung, vibe, G1, G2, G3. Phương án khuyến nghị đặt đầu, gắn `(Recommended)`.
- **Hai lựa chọn khóa đầu tiên:** hướng nội dung (mục 2) và vibe (bảng `00-orchestrator/ice-guided-workflow/references/vibes.md`). Nếu người dùng chưa nói, hỏi một bảng nút gồm cả hai câu. Mặc định đề xuất: `ice-full-episode` + `VB01`.
- **Bản riêng đứng trước bản mẫu:** trước khi đọc một file tham chiếu, kiểm tra `private/<cùng đường dẫn>`. Có thì đọc file đó thay cho file trong kho. File trong kho chỉ là bản mẫu chung.
- **Chỉ nạp skill của công đoạn đang chạy** theo `pipeline.config.json`; không nạp cả bộ.
- **Approval-First:** không tự `approve`, không vượt cổng, không tự xuất bản, không tự chạy render.
- **Dễ hiểu trước, hay sau:** mọi hướng và vibe đi qua `00-orchestrator/ice-guided-workflow/references/clarity.md`. Phương án `(Recommended)` là phương án dễ hiểu nhất, không phải hài hay lạ nhất.
- **Văn tự nhiên mà dễ hiểu là đích đến** (`00-orchestrator/ice-guided-workflow/references/natural.md`): lời đọc nghe như người đang kể, không lộ khung.
- **Vui nhưng không lố:** thứ tự ưu tiên là đúng → dễ hiểu và tự nhiên → vui, theo `00-orchestrator/ice-guided-workflow/references/humor.md`.
- **Tự học trước mỗi cổng:** gọi `learn-context` đúng `--stage` và `--vibe`; áp dụng luật trong khối "Bài học bắt buộc" cuối mỗi SKILL.md.

## 2. Sáu hướng nội dung (`pipeline.config.json › tracks`)

| Mã hướng | Khi nào dùng | Cổng |
|---|---|---|
| `ice-full-episode` | Săn tin 48h / trend → chọn chủ đề → nghiên cứu → hook → script + VO | G1 → G2 → G3 |
| `ice-user-brief` | Đã có chủ đề, brief, link, tài liệu riêng | G1-B → G2 → G3 |
| `vo-polish` | Đã có bản nháp/kịch bản, cần viết lại thành VO đúng vibe, khử mùi AI, khử văn dịch | G3 (một phiếu xác nhận vibe + hướng kể trước) |
| `script-vo-handoff` | Đã chốt thoại, chỉ cần chuẩn hóa thành gói script-vo và bàn giao bộ Edit | G3 → export → handoff |
| `clone-video-mau` | Có link hoặc file video mẫu, muốn script mới chạy theo công thức đó. Đọc `00-orchestrator/ice-guided-workflow/references/clone-video.md` trước | Tách lời → G1-B → G2 → G3 |
| `social-hooks-posts` | Chỉ cần nhanh 2–4 hook, caption, bài social (không qua bộ Edit) | Không bắt buộc cổng |

## 3. Lộ trình kích hoạt skill
1. **Khởi động:** đọc `00-orchestrator/ice-guided-workflow/SKILL.md`; `npm run ice -- status <ID>` hoặc `new <ID> --profile cung-va-cau`; `learn-context --stage topic --vibe VB01`.
2. **G1 — Chủ đề + vibe:** `01-research-and-strategy/ice-auto-research-radar` (săn tin 48h) + `ice-trend-radar` (hoặc G1-B với brief); `topic-keywords` khi cần câu hỏi thật của người xem, tiêu đề, hashtag. Mỗi đề xuất ghi rõ vibe; dừng chọn bằng nút. Chọn luôn phong cách edit: `npm run -s edit:styles -- "<mô tả hình>"` xem bộ Edit làm được không, rồi `npm run ice -- edit-style <ID> --style <mã> --note "..."` trước khi approve G1.
3. **G2 — Hướng kể + hook:** `ice-deep-research` (nguồn `Sxx`, Claim Ledger `Kxx`) + `02-hooks-and-creative/ice-creative-direction`. Mỗi phương án `Hxx` kèm 2 câu VO đọc thử đúng vibe. Dừng chọn bằng nút.
4. **G3 — Script + VO:** `03-vietnamese-writing-humanize/ice-human-writing` (viết cho tai) + `04-spoken-and-production-script/ice-production-script` (contract `script-vo`) + `05-qa-and-editorial-memory/ice-editorial-qa`. `npm run ice -- review <ID>`; dừng duyệt bằng nút.
5. **Bàn giao:** chỉ sau G3 được duyệt: `06-handoff-and-efficiency/ice-production-handoff` → `export <ID>` → `handoff <ID> --project <du-an-edit>`.
6. **Học liên tục:** `05-qa-and-editorial-memory/ice-editorial-memory` mỗi khi có góp ý và sau mỗi tập (feedback → learn-suggest → lesson confirm → lessons-sync).

## 4. Tự nâng cấp
- Skill cộng đồng: `npm run skills:check` / `skills:sync` (14 nguồn GitHub trong `sources.registry.json`, `npm run ice` tự kiểm tra mỗi 60 phút; `--offline` để bỏ qua).
- Skill nội bộ: luật đã xác nhận được `lessons-sync` tự ghi vào khối "Bài học bắt buộc" của skill phụ trách, nên lần sau mọi phiên đều đọc được.

<!-- lessons:start -->
## Bài học bắt buộc (tự sinh từ `lesson confirm`, không sửa tay)
_Chưa có._
<!-- lessons:end -->
