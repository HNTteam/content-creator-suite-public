# Format router (không format mặc định cao hơn)
| ID | Format | Cast / cách dùng |
|---|---|---|
| F01 | Solo storytelling | 1 người/nhân vật, kể trực diện |
| F02 | Duo dialogue | 2 vai có mục đích khác nhau |
| F03 | Multi-character | >=3 vai khi tình huống cần |
| F04 | Voiceover storytelling | narrator, không cần nhân vật hình |
| F05 | Mini documentary | footage/đồ họa, narrator tùy chọn |
| F06 | Visual explainer | diagram/animation, narrator tùy chọn |
| F07 | Deep reflection | solo/narrator, nhẹ nhàng |
| F08 | Business storytelling | quyết định, cạnh tranh, kết quả |
| F09 | Situational comedy | cast linh hoạt, không ép joke |
| F10 | Visual storytelling | không thoại hoặc ít thoại, text/visual carry |
| F11 | POV storytelling | góc nhìn giả định ghi rõ nếu hư cấu |
| F12 | Economic investigation | bóc cơ chế bằng chứng |
| F13 | Narrative essay | voiceover hoặc bài kể |
| F14 | Hybrid | phối hợp có lý do |
| F15 | Written editorial | bài viết, không scene/timing bắt buộc |
Cast_mode = solo/dialogue/multi/narrator/none. F01 solo; F02 dialogue; F03 multi; F04 narrator; F10 none hoặc narrator; F15 none. Format khác linh hoạt. Không tự gọi Cung/Cầu nếu profile neutral. F15 dùng segments là đoạn văn `seconds=0`, `speaker=TEXT`, visual tùy chọn. F10 silent dùng `speaker=NONE`, `text=""`, có on_screen và visual; hook phải nằm trong on_screen cảnh đầu. Video mặc định 45–90s, 9:16, 1080x1920; long 4–8 phút chỉ khi user muốn. Tính nhịp đọc 3.2–4.5 âm tiết/giây tham khảo, cộng pause; đếm whitespace chỉ proxy tiếng Việt; không báo đã đọc/thu âm nếu chưa.
