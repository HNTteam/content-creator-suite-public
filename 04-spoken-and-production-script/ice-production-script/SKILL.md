---
name: ice-production-script
description: >-
  Giai đoạn G3 cho video (V1.1) — chuyển hướng kể đã duyệt thành script + voice over đúng vibe (deliverable script-vo): lời đọc nguyên văn theo timecode, chữ lớn trên hình, ý đồ hình, cách đọc, khối giọng đọc. Bản dựng chi tiết ice-production-1 chỉ khi người dùng yêu cầu.
---

# Script + Voice Over G3 (`ice-production-script`)

## Khi nào sử dụng
- Ở **Cổng G3** cho mọi video (`F01–F14`), sau khi G2 đã duyệt `Hxx`. Bài viết `F15` dùng `engine/templates/script-written.json`.

## Mặc định: `deliverable: "script-vo"` (đầu ra cho bộ Edit)
1. Điền `engine/templates/script-vo.json` theo `references/script-vo.md`:
   - Cấp script: `vibe` đã duyệt, `hook` nguyên văn, `vo` gồm `voice` (trùng Vxx của hướng kể), `tone`, `pace` theo bảng `00-orchestrator/ice-guided-workflow/references/vibes.md`, `tts_voice` (nếu đã có), `pronunciation`.
   - Khối `clarity` (V1.2, bắt buộc): `question`, `answer`, `steps` (2–5), `key_numbers` (≤ 5, nên ≤ 3), `terms` ("thuật ngữ: giải thích"). `qa.clarity` = true chỉ khi kiểm "xem lần đầu" đạt.
   - Khối `humor` (V1.3, bắt buộc): `level` và từng câu đùa (`segment`, `type`, `line` trích nguyên văn, `serves`), tối đa một câu mỗi đoạn. Xem `00-orchestrator/ice-guided-workflow/references/humor.md`.
   - Mỗi đoạn: `beat`, `text` (lời đọc, viết như miệng đọc), `on_screen` (≤ 10 chữ), `visual` (ý đồ hình một câu), `voice_text` (đúng lời của `text` + thẻ cảm xúc), `delivery` (tông, nhấn, nghỉ; đoạn đổi không khí thì thêm `; nhạc: <cụm ngắn>`, câu chốt hài thêm `; ngắt nhạc trước: "<từ>"`, theo mẫu trong `references/script-vo.md`), `claim_ids`, `seconds`.
   - VB01: các beat đi theo dây dẫn biên tập trong `vibe-v3-hct.md` mục 1 (ưu tiên bản `private/`).
   - **Thẻ cảm xúc (V1.9, bắt buộc):** đọc `00-orchestrator/ice-guided-workflow/references/emotion.md`. Viết xong lời sạch rồi mới vẽ mạch cảm xúc và gắn thẻ; mỗi dòng mở bằng một thẻ; `text` không bao giờ có thẻ.
2. Không viết cast bible, bối cảnh, góc máy, asset, continuity. Bộ Edit tự chọn hướng edit, style, nhạc, SFX, phụ đề.
3. Chạy `npm run ice -- lint <file.json>`: xem nhịp âm tiết/giây, mật độ số (> 8 số/phút là quá dày), thẻ cảm xúc lạ hoặc quá dày, chữ lớn quá 10 chữ, chữ số trong lời đọc. Sửa rồi mới nộp.
4. Nộp `npm run ice -- submit <ID> script <file.json>` → `npm run ice -- review <ID>` → trình toàn văn → **dừng chờ duyệt G3 bằng nút**.

## Tùy chọn: bản dựng chi tiết (`production`, `ice-production-1`)
Chỉ khi người dùng yêu cầu rõ (VD quay thật nhiều bối cảnh). Khi đó điền thêm `production` theo `references/production-script.md` và template `script.json`. Export sẽ có thêm `production-script.md`, `shot-list.csv`.

## Skill cộng đồng hỗ trợ (nhóm `04-spoken-and-production-script`)
- `spoken-script`: đo nhịp văn nói theo thời lượng.
- `video-scriptwriter`: kiểm lời dẫn theo beat.
- `video-production`: chỉ dùng cho bản dựng chi tiết.

## Tài liệu tham chiếu
- `references/script-vo.md`: contract script + VO và gói `ice-handoff-3`.
- `references/production-script.md`: bản dựng chi tiết (tùy chọn).
- `references/formats.md`: `cast_mode` và định dạng video/silent/written.

<!-- lessons:start -->
## Bài học bắt buộc (tự sinh từ `lesson confirm`, không sửa tay)
- **[VB01 · script]** Lời đọc liền mạch, câu sau nối ý câu trước, không đổi lượt bằng câu cụt; kết quay lại vật mở đầu và có điểm nhấn _(key loi-lien-mach; bằng chứng E002:10, E002:17)_
- **[VB01 · script]** Không cố nhét bảo hiểm giá; chỉ nhắc khi câu chuyện tự cần. Ưu tiên kể chuyện hàng hóa vui hài đúng concept Cung và Cầu _(key ke-chuyen-hang-hoa-vui; bằng chứng E003:9)_
- **[VB01 · script]** Ý khó nhất phải có một ví dụ đời thường Việt Nam (như vé xe Tết), nói rõ chuyện đang kể là gì ngay đoạn đầu, không dùng thuật ngữ giao dịch trong lời đọc _(key vi-du-doi-thuong; bằng chứng E004:12, E004:14)_
- **[VB06 · script]** Tập hài mở thẳng vào một tình huống cụ thể và ở trong đúng tình huống đó tới hết bài; kiến thức bật ra từ tình huống, không chèn thêm chuyện thời sự bên ngoài _(key mot-tinh-huong-hai; bằng chứng E005:5, E005:10)_
<!-- lessons:end -->
