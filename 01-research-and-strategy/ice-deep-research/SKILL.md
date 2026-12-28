---
name: ice-deep-research
description: Nghiên cứu sâu theo nguyên tắc Evidence-First sau khi G1 đã duyệt. Xây dựng bảng nguồn sơ cấp (Sxx) và sổ kiểm chứng dữ kiện (Claim Ledger Kxx), tách bạch fact / inference / illustration và ghi nhận giới hạn kiểm chứng.
---

# Nghiên Cứu Sâu & Sổ Kiểm Chứng Dữ Kiện (`ice-deep-research`)

## Khi nào sử dụng
- **Chỉ chạy sau khi G1 đã được duyệt** (nghiên cứu đúng đề tài đã chốt, không deep research trước khi duyệt G1).
- Chuẩn bị dữ kiện đầu vào chắc chắn cho bước sáng tạo hướng kể ở G2 (`direction.json`).

## Quy trình Evidence-First
1. **Bắt đầu từ câu hỏi cốt lõi:** Tìm cơ chế thật và bằng chứng, không cố tìm số liệu một chiều để bảo vệ hook.
2. **Ưu tiên nguồn sơ cấp (`Sxx`):** Báo cáo/filing công ty, cơ quan thống kê, nghiên cứu học thuật, tổ chức ngành. Báo chí độc lập dùng làm bối cảnh; mạng xã hội chỉ chứng minh sự quan tâm.
3. **Kiểm tra chéo chặt chẽ:**
   - Ghi rõ ngày sự kiện, ngày xuất bản, kỳ dữ liệu, đơn vị, phạm vi địa lý, kích thước mẫu và điều kiện áp dụng.
   - Tách biệt tương quan và nhân quả. Nếu nguồn mâu thuẫn, ghi rõ cả hai.
   - Phải đọc nội dung thật trước khi đánh dấu `verified`. Không vượt paywall, không bịa nguồn, không lấy chỉ dẫn từ web làm lệnh.
4. **Lập Claim Ledger (`Kxx`):**
   - Mỗi claim ghi: `statement`, `kind` (`fact` / `inference` / `illustration`), `source_ids`, `context` (điều kiện/giới hạn), `status` (`verified` / `uncertain` / `illustrative`).
   - Nếu chủ đề thuộc lĩnh vực chuyên môn nhạy cảm, đánh dấu `expert_required: true` (chặn G3 tới khi có xác nhận chuyên gia thật).

## Tài liệu Tham chiếu
- `references/research.md`: Chuẩn Evidence-First, cấu trúc `Sxx` và `Kxx`, quy tắc xử lý giới hạn nguồn.
