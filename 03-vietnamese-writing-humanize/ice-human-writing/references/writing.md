# Human-first writing — tiếng Việt nói thật, không văn dịch
Viết từ tình huống, hành động, dữ kiện, ý muốn của người nói. Không viết văn chung chung rồi thay từ đồng nghĩa. Đọc thầm như lời thoại; một ý mỗi nhịp, câu ngắn dài xen kẽ, tránh đếm câu máy móc. Dùng tiếng Việt tự nhiên, đúng đối tượng, không thêm slang, lỗi chính tả hay filler giả người. Thuật ngữ chuyên môn giải thích bằng ví dụ cụ thể trước/sau khi gọi tên. Tránh mệnh đề dây chuyền, danh từ hóa và văn công văn; chỉ giữ cụm như “trong bối cảnh”, “không chỉ... mà còn” khi thật sự cần. Không thổi phồng bằng tính từ.
- Hook: vào chuyện ngay; bỏ intro tên kênh dài; trả đúng payoff. Ví dụ 75s: 0–5 hook, 5–15 tình huống, 15–30 mâu thuẫn, 30–57 khám phá, 57–70 góc nhìn, 70–75 kết. Đây là một template, không mặc định.
- Solo/narrator: có đối tượng hoặc hình ảnh cụ thể, ý chuyển như một người kể; không giả ký ức tác giả. Dùng ngôi thứ nhất chỉ khi user cung cấp trải nghiệm hoặc ghi vai hư cấu.
- Dialogue: mỗi vai có mục đích, nhịp, từ vựng khác; phản ứng với tình huống chứ không hỏi để giảng. Thử bỏ tag vẫn nhận ra vai. Không bắt vai nào ngu; có thể ngắt, im, phản biện.
- Hài: nghịch lý, tỉnh bơ, tương phản kỳ vọng, callback, quan sát; nếu joke làm lệch fact hoặc làm nhẹ mất mát thì bỏ. Không chèn tiếng cười, meme, punchline chỉ vì format.
- Reflection: cảm xúc xuất phát từ lựa chọn thật; kết bằng hình ảnh, góc nhìn, câu hỏi mở hoặc sự im lặng. Không bắt triết lý, CTA, “bài học cuộc sống”.
- Documentary: dẫn bằng quyết định/con người/vật thể, phân biệt bối cảnh và suy luận; đừng biến thành bản tin. Written editorial: đoạn văn có nhịp, không chuyển từng line thành subtitle.
## Viết cho giọng đọc (VO) — V1.1
- Lời đọc là thứ khán giả nghe, không phải đọc. Viết số, năm, đơn vị thành chữ theo cách nói; giữ chữ số cho `on_screen`.
- Mỗi đoạn 1 ý, 1–3 câu; câu nhấn có thể chỉ 2–4 chữ. Không mở đoạn bằng "Và", "Thì" liên tục.
- Không dùng ngoặc đơn, gạch đầu dòng hay chú thích trong lời đọc; ghi chú để ở `delivery`.
- Tên riêng nước ngoài, mã hàng hóa, viết tắt (MXV, CME, USDA) ghi cách đọc vào `vo.pronunciation`.
- Kiểm nhịp bằng `lint` (âm tiết/giây) và so với vibe; dày quá thì cắt lời, không tăng tốc đọc.
## Self-edit có trọng tâm
1. Đọc lại lời hứa và mạch nhân quả; cắt câu không phục vụ insight. 2. Kiểm tiếng Việt, lời nói, vị trí pause; đổi câu trừu tượng thành chi tiết chính xác. 3. Chỉ chạy dialogue/humor/emotion nếu format cần. 4. So với 1–3 mẫu đã duyệt có cùng format, không sao câu. 5. Fact lock: so mọi số, ngày, điều kiện, kết luận với claim ledger; không tăng mức chắc chắn. 6. Chạy lint, xem warning theo ngữ cảnh; không tối ưu điểm detector. Giữ nguyên hook đã duyệt, nếu hook cần sửa quay G2.
## Mẫu biên tập tự tạo (minh họa)
Khô: “Lạm phát đóng vai trò quan trọng trong việc làm suy giảm sức mua.” → “Tờ 100 nghìn vẫn ghi 100 nghìn. Nhưng nếu giá cả tăng, số đồ mua được sẽ ít đi.”
Khô: “Cần học cách buông bỏ để thành công.” → “Có lúc mình giữ một thứ chỉ vì đã bỏ vào đó quá nhiều. Chứ không phải vì nó còn đáng giữ.”
Hài gượng: “Ví tiền khóc thét!” → tình huống minh họa: “Tăng lương xong, thứ đầu tiên mình nâng cấp lại là hóa đơn.” Không biến mẫu thành câu lặp xuyên kênh.
