---
name: ice-auto-research-radar
description: Tự động săn tin 48h miễn phí (6 luồng Google News Hàng hóa/MXV/Tài chính + 5 kênh YouTube quốc tế), lọc trùng local và chấm điểm chọn đúng 3 chủ đề theo chuẩn biên tập của kênh. Kích hoạt trực tiếp khi người dùng gọi tìm tin/nghiên cứu nội dung; mọi thao tác lựa chọn và duyệt bài bắt buộc dùng nút bấm click chuột (`ask_question`).
---

# Auto Research Radar (`ice-auto-research-radar`)

## Vai trò
Skill dùng **trực tiếp khi gọi Agent** (không cần n8n, không cần cài server hay bot bên ngoài). Khi người dùng yêu cầu săn tin/tìm chủ đề, Agent chạy quét RSS 48 giờ miễn phí trên máy, tự lọc trùng với lịch sử đã dùng, rồi chấm điểm chọn **đúng 3 chủ đề** khớp chuẩn biên tập của kênh trong `references/vibe-v3-hct.md`.

## Quy trình 3 Bước (Bắt buộc dùng nút Click chuột `ask_question`)

### Bước 1 — Chọn Phạm vi Quét (Click chuột nếu người dùng chưa nêu rõ)
Nếu người dùng chỉ gọi chung chung (VD: *"Săn tin hôm nay"*, *"Research content mới"*), mở bảng nút chọn click chuột (`ask_question`):
- `(Recommended) Toàn diện (đủ ba lớp A, B, C theo tỷ lệ của kênh)`
- `Tập trung Hàng hóa Phái sinh & MXV (Nông sản, Kim loại, Năng lượng, Nguyên liệu công nghiệp, phòng hộ giá)`
- `Tập trung Kinh tế Đời sống & Tài chính Hành vi (Sức mua, lạm phát, định giá, tâm lý FOMO)`
- `Quét theo từ khóa / chủ đề riêng tôi sắp nhập`

### Bước 2 — Quét RSS 48h & Lọc theo 4 Luật Thép
Chạy lệnh local (miễn phí 100%, tự lọc trùng với `ice-workspace/research-history.json`):
```powershell
npm run research:scan
```
Đọc kết quả tại `ice-workspace/research-radar-latest.json` (từ 11 nguồn trong `references/rss-sources-hct.json`), loại bỏ toàn bộ tin chung chung/PR/nhận định giá sáo rỗng và chọn ra **ĐÚNG 3 CHỦ ĐỀ (`R01`, `R02`, `R03`)** theo **4 Luật Thép** trong `references/ai-curator-prompt-v3.md` (có bản `private/` thì đọc bản đó):
1. **Tín hiệu nóng 24–48h hoặc nghịch lý đời sống vs. cơ chế thị trường** (ưu tiên 4 nhóm hàng hóa MXV, chuỗi cung ứng, chi phí nguyên liệu doanh nghiệp, tài chính hành vi).
2. **Bắt buộc moi ra đúng 1 con số đối lập cụ thể có thật trong nguồn gốc** kèm tên nguồn + kỳ dữ liệu (không có số cụ thể → **đánh rớt ngay**, cấm bịa số).
3. **Hook tối đa 18 chữ (đọc vừa khít 5 giây đầu) + 3 câu hỏi khán giả chắc chắn thắc mắc** (mở bằng vật quen / nghịch lý tỉnh bơ, dẫn mạch Hiện tượng → Cơ chế → Mắt xích hàng hóa/phòng hộ).
4. **Xuất sẵn 2 món dùng ngay + Phiếu chủ đề bằng tiếng Việt tự nhiên:**
   - Nhãn: `Tuyến (C01–C10)`, `Lớp (A / B / C)`, `Mặt hàng & cơ chế`, `Điểm /100`, vượt 3 câu khóa VIBE *(Có đáng xem? Có đáng nhớ? Có đúng hướng kênh?)*.
   - **(a) Dàn ý Video ngắn 60–75s** theo 6 nhịp (Mở → Mâu thuẫn → Mở rộng → Giải mã → Kết nối chủ đề kênh → Kết đọng góc nhìn).
   - **(b) Bài đăng Facebook ~150 chữ** tự nhiên, không văn dịch, không hô hào mua bán (có lưu ý rủi ro biến động/ký quỹ nếu nói về phái sinh/phòng hộ).

### Bước 3 — Trình 3 Thẻ Chủ Đề & Chọn Bằng Nút Click Chuột (`ask_question`)
Trình bày gọn rõ 3 thẻ `R01`, `R02`, `R03` kèm link nguồn, sau đó **BẮT BUỘC mở bảng lựa chọn click chuột (`ask_question`)**:
- `(Recommended) Duyệt làm bài R01 — [Tên chủ đề R01]`
- `Duyệt làm bài R02 — [Tên chủ đề R02]`
- `Duyệt làm bài R03 — [Tên chủ đề R03]`
- `Bỏ qua cả 3 — Quét lại góc khác hoặc nhập đề tài riêng`

Ngay sau khi người dùng click chọn 1 chủ đề, mở tiếp 1 câu hỏi click chuột ngắn chọn hướng triển khai:
- `(Recommended) Chạy tiếp G2 -> G3 (Nghiên cứu sâu nguồn sơ cấp + 2-4 Hook + Kịch bản dựng chi tiết cho phòng Edit)`
- `Viết ngay bản hoàn chỉnh Bài Facebook (~150–250 chữ) chuẩn tiếng Việt tự nhiên`
- `Viết ngay Kịch bản Video ngắn 60–75s hoàn chỉnh (bỏ qua bước đề xuất thêm hook)`

## Tài liệu Tham chiếu Nội bộ
- `references/vibe-v3-hct.md`: Chuẩn biên tập của kênh (tỷ lệ ba lớp, nhóm chủ đề, 3 câu khóa VIBE, thang điểm 100).
- `references/rss-sources-hct.json`: 6 luồng Google News 48h (Hàng hóa/MXV/Chuỗi cung ứng/Đời sống) + 5 kênh YouTube quốc tế miễn phí.
- `references/ai-curator-prompt-v3.md`: Bộ 4 Luật Thép lọc tin & cấu trúc thẻ chủ đề.
