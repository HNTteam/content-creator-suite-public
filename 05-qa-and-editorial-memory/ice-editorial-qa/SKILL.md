---
name: ice-editorial-qa
description: Kiểm duyệt chất lượng trước G3 (V1.1) theo 12 Hard Gates và Rubric 100 (>= 90 + đạt 100% hard gates), tập trung vào script + voice over đúng vibe, sẵn sàng thu/TTS và bàn giao bộ Edit.
---

# Kiểm Duyệt Chất Lượng G3 (`ice-editorial-qa`)

## Khi nào sử dụng
- Bắt buộc trước khi `submit` script ở **G3** và trước khi export/handoff.

## 12 Hard Gates (không bù bằng điểm)
1. Đúng `hook` nguyên văn, `angle`, `format`, `scope` và **vibe** đã duyệt ở G1/G2.
2. Đủ Claim Ledger (`Kxx`) và đối chiếu 100% claim trong lời đọc.
3. Không nguồn giả, không suy diễn nguồn chưa đọc.
4. Phân biệt minh họa, không hứa lợi nhuận, không khuyến nghị giao dịch, không giả trải nghiệm cá nhân.
5. Dữ liệu động còn mới, ghi rõ kỳ và đơn vị.
6. Có `expert_review` thực tế nếu `expert_required: true`.
7. Đúng hồ sơ thương hiệu (`profile`) và quyền.
8. **Sẵn sàng thu/TTS và dựng:** mỗi đoạn có `delivery` và `voice_text` với thẻ cảm xúc hợp chuyện, có lên có xuống, không diễn quá (`emotion.md` mục 6); `vo.voice` trùng hướng kể; lời đọc viết như miệng đọc (không ký hiệu, số đọc được); chữ lớn ≤ 10 chữ; nhịp nằm trong khoảng của vibe (`lint`); VO liền mạch vẫn hiểu khi không có hình. (Bản dựng chi tiết: thêm đủ cast, bối cảnh, shot, asset, continuity.)
9. Mọi số trên hình (`on_screen`/`visual`) khớp 100% Claim Ledger.
10. Không nén kịch bản/lời đọc theo Caveman.
11. **Tự nhiên và dễ hiểu (V1.4, `qa.native_voice` + `qa.clarity`):** đọc to cả bài nghe như người đang kể, không có câu ngoài đời không ai nói, không lộ khung, các đoạn nối nhau bằng ý (`natural.md` mục 6); câu hỏi người xem nói ra trong 10 giây đầu; câu trả lời được nói thẳng; tối đa 5 số then chốt (lint không báo quá 8 số/phút); thuật ngữ được giải thích; kiểm "xem lần đầu" trả lời đúng câu hỏi và câu trả lời trong khối `clarity`.
12. **Vui không lố (V1.3, `qa.humor`):** mọi câu đùa đã khai báo và qua bốn câu kiểm trong `humor.md`; không đùa ở câu trả lời chính, cảnh báo rủi ro, thua lỗ, khó khăn của người khác. Không có câu đùa vẫn đạt.

Tập có video mẫu: `qa.originality` và `qa.rights` chỉ được true sau khi `clone-check` đạt và qua ba câu kiểm ở mục 5 của `00-orchestrator/ice-guided-workflow/references/clone-video.md`.

## Rubric 100
**Dễ hiểu (15)** · **Tiếng Việt tự nhiên (15)** · Văn nói / viết cho tai, sẵn sàng thu (10) · Đúng DNA và vibe (10) · Kể chuyện (10) · Hook / giữ chân (10) · Chiều sâu (10) · Chính xác dữ kiện (10) · Khác biệt (5) · Hài/cảm xúc đúng liều vibe (5).
- **>= 90 và đạt mọi Hard Gate:** trình G3.
- **80–89:** tự sửa tối đa 1 lượt rồi kiểm lại.
- **< 80 hoặc trượt Hard Gate:** dừng, báo blocker, quay G2 nếu phải đổi hook/angle.
- VB01 đối chiếu thêm 3 câu khóa VIBE (Có đáng xem? Có đáng nhớ? Có đúng hướng kênh?) trong `vibe-v3-hct.md`.

## Tài liệu tham chiếu
- `00-orchestrator/ice-guided-workflow/references/storycraft.md`: dùng khi chấm "Kể chuyện (10)" (mỗi đoạn thêm một điều mới, câu kết soi lại mở đầu).
- `references/qa.md`: chi tiết Hard Gates, Rubric và cách trình G3.
