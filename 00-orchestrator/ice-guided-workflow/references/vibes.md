# Bảng Vibe → Giọng đọc Voice Over (V1.1)

Đầu ra cuối của bộ Content là **script + voice over đúng vibe đã chọn**. Vibe được chốt ở G1 (hoặc ngay đầu với brief riêng) và khóa xuyên G2, G3. Bảng dưới biến mỗi vibe thành quy tắc viết lời đọc cụ thể. Nhịp đọc tính theo **âm tiết/giây** (tiếng Việt mỗi chữ cách nhau bằng dấu cách là một âm tiết, nên `lint` đếm gần đúng).

| Vibe | Tinh thần | Nhịp đọc | Câu | Hook | Kết | Hài (0–5) | Voice gợi ý |
|---|---|---|---|---|---|---|---|
| **VB01 Cung và Cầu Original** | Giải thích kinh tế bằng chuyện đời: đời sống → cơ chế → chủ đề kênh → góc nhìn | 3,8–4,2 | 6–14 chữ, xen câu cực ngắn để nhấn | Vật quen + nghịch lý hoặc con số đối lập | Một câu đọng, không dạy đời | 2–3 | V01, V06, V02 |
| VB02 Cinematic Documentary | Kể như phim tài liệu, có mốc thời gian, con người, quyết định | 3,2–3,6 | 10–18 chữ, nhiều khoảng lặng | Khung cảnh hoặc mốc thời gian cụ thể | Hệ quả dài hạn, hình ảnh | 0–1 | V07, V04 |
| VB03 Deep Emotional | Chạm cảm xúc từ lựa chọn thật | 3,2–3,5 | Ngắn, nhiều nghỉ | Một khoảnh khắc riêng tư (minh họa, ghi rõ) | Câu hỏi mở hoặc im lặng | 0 | V05, V04 |
| VB04 Business Investigation | Bóc một quyết định kinh doanh như điều tra | 3,8–4,3 | Gọn, động từ mạnh | Câu hỏi "tại sao" có số liệu | Bài học về cơ chế, không khen chê | 1 | V03, V06 |
| VB05 Mystery & Curiosity | Treo câu hỏi, mở dần | 3,6–4,0 | Ngắn, nhiều câu hỏi tu từ có kiểm soát | Bí ẩn cụ thể, không câu view | Lời giải + một chi tiết bất ngờ | 1–2 | V02, V06 |
| VB06 Intelligent Comedy | Hài từ tình huống và nghịch lý, tỉnh bơ; phần giải thích vẫn phải rõ | 3,8–4,3 | Setup dài, punch cực ngắn | Tình huống quen bị đẩy lệch | Callback | 4 (5 khi được yêu cầu) | V01, V08 |
| VB07 Educational Explainer | Giải thích rõ từng bước | 3,6–4,0 | 8–14 chữ, có "thứ nhất/thứ hai" khi cần | Câu hỏi người xem hay gặp | Tóm 1 câu dễ nhớ | 1 | V02, V09 |
| VB08 Inspirational | Truyền động lực có căn cứ | 3,4–3,8 | Nhịp tăng dần | Một con người/quyết định thật có nguồn | Lời mời hành động mềm, không hứa kết quả | 0–1 | V05, V10 |
| VB09 Modern Financial Media | Bản tin tài chính hiện đại, nhanh, sắc | 4,2–4,5 | Ngắn, nhiều số (đọc thành chữ) | Con số + "vì sao" | Điều cần theo dõi tiếp | 1–2 | V09, V03 |
| VB10 Everyday Life | Chuyện đời thường ai cũng gặp | 3,8–4,2 | Văn nói, xưng "mình" | Một cảnh sinh hoạt | Mẹo hoặc góc nhìn nhỏ | 2–3 | V10, V01 |
| VB11 Historical | Lịch sử có bối cảnh | 3,3–3,7 | Trung bình, có mốc năm | Một năm/sự kiện cụ thể | Nối về hiện tại | 0–1 | V07 |
| VB12 Experimental | Thử nghiệm hình thức | Theo concept | Theo concept | Ghi rõ thử nghiệm gì | Ghi rõ | Tùy | Tùy |

## Quy tắc chung khi viết VO theo vibe
1. **Khóa vibe:** Mọi phương án G2 và bản G3 mang đúng `vibe` đã duyệt ở G1. Đổi vibe = trình lại G1.
2. **Một giọng xuyên tập:** `vo.voice` (V01–V10) phải trùng voice của hướng kể đã duyệt; `vo.tone` và `vo.pace` ghi cụ thể theo bảng trên (VD: "Ấm, tỉnh bơ; 4,0 âm tiết/giây, nghỉ 0,5 giây sau punch").
3. **VB01 luôn đi theo dây dẫn 4 nhịp** của `ice-auto-research-radar/references/vibe-v3-hct.md`: mở bằng tình huống → giải mã kiến thức → nối về chủ đề của kênh (lớp A/B, bỏ qua với lớp C) → đọng lại góc nhìn.
4. **Thời lượng gợi ý:** short 45–75 giây (≈ 170–300 âm tiết với VB01). Lint báo dày chữ khi > 4,5 âm tiết/giây.
5. **Thẻ cảm xúc (`voice_text`, V1.9)** cho từng đoạn theo bảng màu của vibe trong `emotion.md`, kèm nhãn cách đọc (`delivery`): tông, chỗ nhấn, chỗ nghỉ. Bộ Edit dùng để thu/TTS và căn hình. Gợi ý nhạc cũng ghi ở cuối `delivery` theo mẫu trong `script-vo.md`, không gắn thành thẻ trong `voice_text`.
6. **Dễ hiểu đứng trên vibe** (`clarity.md`): đoạn có số đọc chậm hơn khoảng 0,3 âm tiết/giây; vibe hài vẫn phải có beat giải thích rõ, punch đặt sau khi người xem đã hiểu.
7. **Tự nhiên, rõ, vui, không lố:** lời đọc theo `natural.md` ở mọi vibe (nghe như người đang kể, không lộ khung); mọi câu đùa theo `humor.md` (rõ ý trước, tối đa một câu đùa mỗi đoạn, bốn câu kiểm).
8. Vibe phụ (VB02–VB12) có bộ nhớ học riêng; không trộn feedback giữa các vibe (`learn-context --vibe VBxx`).
