---
name: ice-guided-workflow
description: Quy chuẩn điều phối Smart Guided Workflow (HCT-ICE V1.1), DNA Cung và Cầu, bảng vibe VB01–VB12 cho voice over, scope check và hợp đồng lệnh CLI engine/ice.py. Đọc trước G1 và mỗi lần resume dự án.
---

# Smart Guided Workflow & State Machine (`ice-guided-workflow`)

## Vai trò
Giữ kỷ luật quy trình **3 cổng duyệt (G1 → G2 → G3)**, khóa phạm vi (`scope_check`), bảo vệ **Content DNA Cung và Cầu (VB01 mặc định)** và điều khiển state machine Python tại `engine/ice.py` (gọi qua `npm run ice -- ...` để tự động đồng bộ skill trước khi chạy).

## Quy tắc Cốt lõi (Ưu tiên cao nhất)
1. **Một yêu cầu tự nhiên → tự làm đến cổng duyệt kế tiếp:** Không hỏi người dùng chọn chế độ `FAST/STANDARD/DEEP` hay chọn lối vào. Tự phân loại:
   - `trend_scan` (tìm content hôm nay/tuần này)
   - `scoped_discovery` (tìm hiểu một chủ đề cụ thể như cà phê, hàng hóa)
   - `user_brief` (brief đã chốt câu hỏi cụ thể)
2. **Thứ tự ưu tiên ràng buộc:** `Phạm vi yêu cầu của user` > `DNA Cung và Cầu (VB01)` > `Vibe phụ (VB02–VB12)`. Không lấp quota bằng chủ đề lạc đề.
3. **Không ép nhân vật:** Nhân vật (Cung & Cầu) luôn tùy chọn. Hỗ trợ đầy đủ solo, voiceover, documentary, đối thoại, silent và bài viết (`F15`).
4. **Hợp đồng CLI (`engine/ice.py`):**
   - Workspace luôn lưu ngoài skill, mặc định `./ice-workspace`.
   - Khởi tạo tập mới: `npm run ice -- new E001 --profile cung-va-cau`
   - Kiểm tra trạng thái / resume: `npm run ice -- status E001`
   - Nộp & duyệt từng cổng: `submit` → trình bày đầy đủ → chờ user duyệt → `approve`
   - Mở lại sửa: `reopen E001 <topic|direction|script> --note "..."` (bắt buộc ghi `feedback` trước khi `reopen`).
   - Xuất gói sau G3: `npm run ice -- export E001`, rồi bàn giao: `npm run ice -- handoff E001 --project <du-an-edit>`
   - Templates JSON chuẩn nằm tại `engine/templates/`; video mặc định dùng `script-vo.json`.
5. **Đầu ra cuối = script + voice over:** G3 trình bản `script-vo` (lời đọc nguyên văn, bản có thẻ cảm xúc theo `references/emotion.md`, chữ lớn ≤ 10 chữ, ý đồ hình, cách đọc). Không yêu cầu cast/bối cảnh/góc máy trừ khi người dùng muốn bản dựng chi tiết.
7. **Dễ hiểu đứng trên vibe (V1.2):** áp dụng `references/clarity.md` ở G1, G2, G3: câu hỏi của người xem, câu trả lời một câu, chuỗi hiểu 2–5 bước, tối đa 3–5 số then chốt, giải thích thuật ngữ, kiểm "xem lần đầu". Phương án khuyến nghị luôn là phương án dễ hiểu nhất.
6. **Vibe khóa giọng:** chọn vibe ở G1 bằng nút; viết VO theo `references/vibes.md` (nhịp âm tiết/giây, độ dài câu, kiểu hook, kiểu kết, mức hài).

## Tài liệu Tham chiếu Nội bộ (Đọc khi cần chi tiết)
**Bản riêng đứng trước bản mẫu:** trước khi đọc một file tham chiếu, kiểm tra `private/<cùng đường dẫn>`. Có thì đọc file đó thay cho file trong kho. File trong kho chỉ là bản mẫu chung.

- `references/clarity.md`: Khung phát triển ý và dễ hiểu (bắt buộc mọi vibe), ca học E001.
- `references/natural.md`: Quy chuẩn văn tự nhiên, dễ hiểu (đọc trước khi viết lời; clarity và humor là công cụ kiểm).
- `references/clone-video.md`: Hướng clone script từ video mẫu (tách lời, giải phẫu, ba kiểu clone, kiểm trùng).
- `references/storycraft.md`: Kỹ thuật kể chuyện cho script ngắn (mục A cho G2, mục B cho G3).
- `references/humor.md`: Quy chuẩn rõ, vui, không lố (công thức đoạn, liều lượng, kiểu hài, ranh giới, bốn câu kiểm).
- `references/vibes.md`: Bảng vibe → giọng đọc VO (nhịp, câu, hook, kết, mức hài, voice gợi ý).
- `references/guided.md`: Quy chuẩn Smart Guided Workflow V1.0.4, 12 Vibe (`VB01–VB12`), tier `CORE → EXTENDED → EXPLORER`, scope check.
- `references/workflow.md`: Hợp đồng lệnh CLI, quy trình G1-A/G1-B, G2, G3, reopen, đường tắt hợp lệ.
- `references/dna.md`: Content DNA Cung và Cầu, đối tượng mặc định, 10 sắc thái giọng (`V01–V10`).
- `references/efficiency.md`: Ngân sách token nội bộ (chỉ áp dụng cho ghi chú nội bộ, tuyệt đối không nén kịch bản/caption tiếng Việt).
