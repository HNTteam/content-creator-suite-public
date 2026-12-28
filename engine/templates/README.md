Templates chỉ là khung, cố ý chưa đủ điều kiện duyệt. Thay toàn bộ placeholder, thêm các option, điền nguồn thật và trạng thái QA trung thực. `example.invalid` không phải nguồn. Không sử dụng fixture test làm nghiên cứu thực tế.

`topic.json` là A (trend_scan); `topic-user-brief.json` là B (user_brief), một đề tài, lưu nguyên văn yêu cầu, constraints và references. B có thể không có tín hiệu trend ở G1; G2 vẫn phải kiểm chứng luận điểm. Các topic V1.0 không có input_mode được hiểu là A.

V1.0.2: `script.json` dùng cho video, `script-written.json` dùng cho F15. Video cần `production` cấp script và từng segment. Đọc reference production-script trước khi điền. `review` hiển thị bản chi tiết trước G3; `export` sau G3 giữ nguyên bản duyệt.

V1.0.4: dùng topic-guided.json cho mọi project CLI mới; trend_scan bỏ user_brief, user_brief giữ một topic, scoped_discovery cho nhiều topic. G2 thêm scope_check ở root và vibe ở mỗi angle; G3 thêm scope_check và vibe ở root. Điền bằng chứng thật, không dùng placeholder.

V1.1.0: `script-vo.json` là mặc định cho mọi video (đầu ra cuối = script + voice over cho bộ Edit). Bắt buộc `deliverable: "script-vo"`, khối `vo` (voice trùng hướng kể đã duyệt, tone, pace), mỗi đoạn có `delivery`, `on_screen` tối đa 10 chữ. `script.json` (bản dựng chi tiết `production`) chỉ dùng khi người dùng yêu cầu rõ.

V1.2.0 (dễ hiểu): mọi hướng kể G2 cần khối `clarity` (question, answer, steps 2–5, ease cao/trung bình/thấp); mọi script G3 cần `clarity` (question, answer, steps, key_numbers ≤ 5, terms "thuật ngữ: giải thích") và `qa.clarity` = true. Bản đã duyệt trước V1.2 vẫn export được.

V1.9.0 (thẻ cảm xúc): mọi đoạn có lời của `script-vo.json` cần `voice_text` = đúng lời `text` + thẻ trong `engine/emotion-tags.json`, mỗi dòng mở bằng một thẻ cảm xúc. Bản đã duyệt trước V1.9 vẫn export được. Xem `emotion.md`.

V1.5.0 (clone video mẫu): tập đã chạy `sample` thì `script-vo.json` cần khối `clone` (`mode`, `samples`, `kept`, `changed`); tập khác không được có khối này. Xem `clone-video.md`.

V1.4.0 (tự nhiên, dễ hiểu): viết trọn bài liền mạch theo `natural.md` rồi mới chia `segments`; `qa.native_voice` = true chỉ sau khi đọc to cả bài. JSON không thêm trường mới.

V1.3.0 (vui không lố): mọi script G3 cần khối `humor` (level, jokes) và `qa.humor` = true. Không có câu đùa thì `level: 0`, `jokes: []`.
