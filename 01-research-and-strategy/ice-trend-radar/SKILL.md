---
name: ice-trend-radar
description: Giai đoạn G1 (G1-A Trend Scan & G1-B Scoped Discovery / User Brief). Quét tín hiệu xu hướng, lọc theo 10 tuyến nội dung (C01–C10) và 15 trụ cột, chấm điểm 6 tiêu chí 23/30, trình bảng chọn CORE -> EXTENDED -> EXPLORER.
---

# Trend Radar & Sàng Lọc Đề Tài G1 (`ice-trend-radar`)

## Dễ hiểu từ G1 (V1.2)
- Mỗi đề xuất ghi thêm: câu hỏi người xem sẽ hỏi, và điều họ cần biết trước để hiểu (thuật ngữ, bối cảnh). Đề tài cần quá nhiều nền để hiểu trong 60 giây thì đánh dấu độ dễ hiểu thấp hoặc đề xuất thu hẹp.

## Khi nào sử dụng
- Ở **Cổng duyệt G1**: khi người dùng yêu cầu "tìm content hôm nay/tuần này" (`trend_scan`), "tìm nội dung về chủ đề X" (`scoped_discovery`), hoặc đưa brief/tài liệu riêng (`user_brief`).

## Nhiệm vụ Chính
1. **Thu thập tín hiệu có kiểm chứng:** Chỉ dùng công cụ web/tài liệu có quyền truy cập; ghi rõ `coverage` (nguồn nào đã truy cập, địa lý, thời gian, nguồn bị chặn). Không nói "trending" khi thiếu bằng chứng.
2. **Phân loại & Lọc 10 tuyến (`C01–C10`):**
   - Phân loại tín hiệu: `hot` (24–72h), `emerging` (3–14 ngày), `evergreen`, `hidden`, hoặc `uncertain`.
   - Kiểm tra lịch sử (`npm run ice -- history`) để tránh lặp insight trong 12–32 tập gần nhất.
   - Chấm 6 tiêu chí gốc (1–5): tò mò, kiến thức, kiểm chứng, hình ảnh, brand, khả thi. Ngưỡng đạt: **>= 23/30**, trong đó `verification >= 4` và `brand >= 4`.
3. **Trình bày G1 theo đúng thứ tự Tier:**
   - Trình **CORE** trước (đúng DNA + C01–C10, VB01) → **EXTENDED** (góc mở rộng vẫn VB01) → **EXPLORER** (vibe phụ VB02–VB12 nhưng vẫn đúng scope).
   - Luôn có mục **T00 / B — Nhập yêu cầu riêng** ở cuối danh sách.
   - Đánh dấu 1 đề xuất tốt nhất, nộp bằng `npm run ice -- submit <ID> topic <file.json>` (theo mẫu `engine/templates/topic-guided.json` hoặc `topic-user-brief.json`) và **dừng chờ người dùng duyệt G1**.

## Skill Hỗ trợ Tự động & Cộng đồng (trong cùng nhóm `01-research-and-strategy`)
- `ice-auto-research-radar`: Quét nhanh RSS 48h trực tiếp khi gọi (`npm run research:scan` — 6 luồng Google News Hàng hóa/MXV + 5 kênh YouTube quốc tế), lọc trùng local theo 4 Luật Thép và trình 3 chủ đề dạng nút chọn click chuột (`ask_question`).
- `mkt-content-strategy`: Khung chiến lược nội dung, phân bổ trụ cột & góc tiếp cận.
- `social-niche-research` & `social-content-matrix`: Phân tích ngách và lập ma trận ý tưởng theo chủ đề.

## Tài liệu Tham chiếu
- `references/pillars.md`: 10 tuyến nội dung (`C01–C10`), 15 trụ cột và cách đặt tỷ trọng.
- `references/trend.md`: Quy chuẩn Trend Radar, phân loại tín hiệu, thang điểm 6 tiêu chí (23/30) và thang xếp hạng 100.

<!-- lessons:start -->
## Bài học bắt buộc (tự sinh từ `lesson confirm`, không sửa tay)
- **[VB07 · topic]** Clone video phân tích kỹ thuật thì giữ chủ đề và nhịp của mẫu, nhưng chỉ nói về hàng hóa _(key clone-ptkt-hang-hoa; bằng chứng E006:9, E007:9, E008:9, E009:10, E010:9)_
<!-- lessons:end -->
