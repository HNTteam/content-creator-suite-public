---
name: ice-creative-direction
description: Giai đoạn G2 — Sáng tạo 2–4 hướng kể (H01–H04) và hook nguyên văn, chọn Format (F01–F15), Voice Mode (V01–V10), cấu trúc Story Beats, thời lượng và payoff. Dừng duyệt G2 trước khi viết script.
---

# Sáng Tạo Hướng Kể, Hook & Format G2 (`ice-creative-direction`)

## Khi nào sử dụng
- Ở **Cổng duyệt G2**, ngay sau khi `ice-deep-research` hoàn tất bảng nguồn (`Sxx`) và Claim Ledger (`Kxx`).

## Nhiệm vụ Chính
1. **Đề xuất 2–4 phương án thực sự khác biệt (`H01..H04`):**
   - Khác nhau về câu hỏi/góc tiếp cận, cách trả lời và hình thức kể (không chỉ đổi câu mở đầu).
   - Ưu tiên có ít nhất 1 phương án solo / voiceover / no-character nếu phù hợp.
   - Mỗi phương án trình bày đầy đủ: `ID`, **hook nguyên văn**, `premise`, `audience`, `insight`, `story beats`, `format ID (F01–F15)`, `voice ID (V01–V10)`, `vibe (VBxx)`, `thời lượng`, `visual`, `mức hài (0–5)`, `payoff`, kèm **khuyến nghị và tradeoff**.
   - **Khối `clarity` (bắt buộc, V1.2):** `question` (câu hỏi người xem), `answer` (câu trả lời một câu), `steps` (chuỗi hiểu 2–5 bước), `ease` (`cao`/`trung bình`/`thấp`) theo `00-orchestrator/ice-guided-workflow/references/clarity.md`. Engine từ chối nộp G2 nếu thiếu.
   - **Mạch kể (V1.5):** áp dụng mục A của `00-orchestrator/ice-guided-workflow/references/storycraft.md` (thử kể một câu, điều người xem đang tin, một vật xuyên suốt nếu hợp); ghi kết quả vào `premise` và `insight`.
   - **Lời tự nhiên:** hook và 2 câu VO đọc thử phải nghe như người đang nói, theo `00-orchestrator/ice-guided-workflow/references/natural.md`; đọc to trước khi trình.
   - **Chất hài:** nêu mức hài và một câu đùa mẫu cho mỗi phương án, theo `00-orchestrator/ice-guided-workflow/references/humor.md`; câu đùa phải bật ra từ ý chính.
   - **Khuyến nghị:** đặt `(Recommended)` cho phương án dễ hiểu nhất trong các phương án đạt; nói rõ phương án hài/lạ hơn đánh đổi độ dễ hiểu ra sao.
   - **VO đọc thử (bắt buộc, V1.1):** 2 câu lời đọc mẫu ngay sau hook, viết đúng nhịp và kiểu câu của vibe đã khóa (`00-orchestrator/ice-guided-workflow/references/vibes.md`), để người dùng nghe được giọng trước khi chọn. Ghi thêm `tone` và `pace` dự kiến.
   - Ưu tiên format có voice over (F04 Voiceover, F05 Mini documentary, F06 Visual explainer, F12, F13) vì đầu ra cuối là script + VO cho bộ Edit; format có nhân vật vẫn dùng được nếu người dùng chọn.
   - **Dựng được:** theo phong cách edit đã chọn ở G1 (`status <ID>` › `edit_style`: `cast`, `seconds`, `inputs`, `cannot`). Submit trả `edit_fit` thì sửa hoặc nêu trong đánh đổi.
2. **Nguyên tắc Hook & Story Library:**
   - Hook 0–5s cho short-form; vào thẳng chuyện, không hứa quá dữ kiện trong Claim Ledger, không bịa số hay trải nghiệm ngôi "tôi" giả, không FOMO.
   - Kiểm tra đa dạng với 3–5 tập gần nhất (tránh trùng kiểu hook, thứ tự beat, sắc thái giọng, kiểu kết).
3. **Nộp & Dừng duyệt G2:**
   - Điền contract `engine/templates/direction.json`, nộp bằng `npm run ice -- submit <ID> direction <file.json>`.
   - Trình bày các phương án bằng lựa chọn click chuột và **dừng chờ duyệt G2**. Nếu user chọn `Hxx` kèm yêu cầu sửa hook/format → phải submit revision mới rồi mới approve.

## Skill Cộng đồng Hỗ trợ (trong cùng nhóm `02-hooks-and-creative`)
- `social-hook-generator`, `social-voice-builder`, `social-reels-scripting`: Kho công thức hook, xây dựng giọng thương hiệu và cấu trúc Reels.
- `story-dialogue`, `story-joke-engineering`, `story-voice-analysis`: Kỹ thuật xây dựng đối thoại có cá tính riêng, cấu trúc hài thông minh và phân tích sắc thái giọng.

## Tài liệu Tham chiếu
- `references/creative.md`: Quy chuẩn thiết kế hướng kể, Hook, Story Library 15 kiểu và kiểm tra đa dạng.
- `references/formats.md`: Bảng định tuyến 15 Format (`F01–F15`), quy tắc `cast_mode` và tốc độ đọc tiếng Việt tham khảo (3.2–4.5 âm tiết/giây).

<!-- lessons:start -->
## Bài học bắt buộc (tự sinh từ `lesson confirm`, không sửa tay)
_Chưa có._
<!-- lessons:end -->
