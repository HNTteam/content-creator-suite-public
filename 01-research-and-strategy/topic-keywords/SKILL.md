---
name: topic-keywords
description: Tra người xem đang gõ gì trên YouTube và Google về một chủ đề (gợi ý tìm kiếm tiếng Việt, miễn phí), gom theo ý định, rồi dùng để chọn câu hỏi của tập ở G1 và viết tiêu đề, mô tả, hashtag sau G3. Dùng khi cần từ khóa, tiêu đề dễ tìm, SEO YouTube, hashtag.
---

# Từ khóa người xem (`topic-keywords`)

```powershell
npm run -s topic:keywords -- "<chủ đề 1–4 chữ>"
```
Kết quả lưu 24 giờ trong `ice-workspace/keywords/`. Lệnh báo không lấy được thì bỏ qua và làm tiếp.

## Dùng ở G1
- Lấy 1–3 câu trong nhóm **Muốn hiểu** làm "câu hỏi khán giả sẽ hỏi", giữ gần cách họ gõ.
- Các từ khóa cùng ý định, cùng câu trả lời thì gom vào một tập. Khác ý định thì là tập khác; chữ giống nhau chưa đủ để gom.
- Nhóm **Tin nóng** chỉ hợp tập làm ngay, chủ đề lâu dài thì bỏ.
- Từ khóa không thay 4 Luật Thép: vẫn cần con số có nguồn và đúng hướng kênh.

## Gói đăng, sau khi G3 được duyệt
Viết `ice-workspace/projects/<ID>/goi-dang.md`, tách khỏi gói xuất, **không đổi lời đọc đã duyệt**:
- 3 tiêu đề, mỗi cái tối đa 60 ký tự, từ khóa chính nằm trong nửa đầu, không hứa điều video không trả lời.
- Mô tả 2–4 câu: câu đầu trả lời đúng câu hỏi chính; nguồn số liệu ở cuối.
- 5–8 hashtag từ từ khóa có thật trong kết quả, viết liền, không dấu cách.

## Không làm
- Không ghi số lượt tìm hay "nhiều người tìm nhất": nguồn này không có số đó.
- Không lấy từ khóa kiểu "có nên mua" làm lời khuyên mua bán.
- Không gửi tên khách hàng, tên dự án hay thông tin chưa công bố làm từ khóa.

Nguồn cách làm: `references/nguon.md`.

<!-- lessons:start -->
## Bài học bắt buộc (tự sinh từ `lesson confirm`, không sửa tay)
_Chưa có._
<!-- lessons:end -->
