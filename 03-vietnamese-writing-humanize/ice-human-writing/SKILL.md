---
name: ice-human-writing
description: Viết và biên tập kịch bản/bài viết tiếng Việt nói thật, tự nhiên (Human-First Vietnamese), không văn dịch, không mùi AI, khớp DNA Cung và Cầu và hồ sơ nhân vật tùy chọn. Chạy quy trình Self-Edit 6 bước + Fact Lock trước khi đưa vào G3.
---

# Viết & Biên Tập Tiếng Việt Tự Nhiên (`ice-human-writing`)

## Khi nào sử dụng
- Sau khi **G2 đã được duyệt (`Hxx`)**, để viết toàn bộ lời thoại/nội dung gốc trước khi hoàn thiện kịch bản dựng G3.
- Hoặc khi người dùng gửi bản nháp cần biên tập lại cho tự nhiên, khử mùi AI / văn dịch.

## Nguyên tắc Human-First Tiếng Việt
0. **Đích đến (V1.4): văn tự nhiên mà dễ hiểu.** Đọc `00-orchestrator/ice-guided-workflow/references/natural.md` trước khi viết. Kể trọn câu chuyện thành một bài liền mạch trước, chia đoạn sau. Các mục 5b và 5c dùng để kiểm, không phải khuôn cho từng đoạn.
1. **Viết từ tình huống, hành động và cơ chế thật:** Không viết đoạn văn trừu tượng rồi thay từ đồng nghĩa. Giải thích thuật ngữ chuyên môn bằng ví dụ đời thường cụ thể ngay trước hoặc sau khi gọi tên.
2. **Tiếng Việt nói thật (Spoken Naturalness):**
   - Đọc thầm như lời nói; 1 ý mỗi nhịp, câu ngắn dài xen kẽ tự nhiên.
   - Tránh mệnh đề dây chuyền, danh từ hóa kiểu văn công văn và văn dịch máy ("đóng vai trò quan trọng trong việc...", "trong bối cảnh...", "không chỉ... mà còn..." trừ khi thật sự cần).
   - Không thêm slang gượng, lỗi chính tả hay filler giả người. Không thổi phồng bằng tính từ.
3. **Giữ đúng lời hứa & Fact Lock:**
   - Giữ nguyên hook đã duyệt ở G2 (nếu cần đổi hook phải quay lại G2).
   - Đối chiếu 100% số liệu, ngày tháng, điều kiện và mức độ chắc chắn với Claim Ledger (`Kxx`); tuyệt đối không tăng mức chắc chắn khi biên tập.
4. **Nhân vật tùy chọn:** Chỉ đọc `references/character-optional.md` khi người dùng/G2 chọn dùng nhân vật Cung & Cầu. Không tự gán trải nghiệm cá nhân giả cho tác giả.
5. **Viết cho tai (V1.1, bắt buộc với voice over):**
   - Đọc to được ngay: số viết thành chữ theo cách đọc ("ba phẩy năm phần trăm", "hai nghìn không trăm hai mươi sáu"), không viết tắt, không ký hiệu (%, $, /) trong lời đọc. Chữ số chỉ để ở `on_screen`.
   - Mỗi đoạn VO là một nhịp thở; chỗ nghỉ bằng dấu chấm, không dùng dấu ba chấm tràn lan. Tránh hai từ đồng âm cạnh nhau gây nghe nhầm.
   - Nhịp, độ dài câu, kiểu hook và kiểu kết theo đúng vibe trong `00-orchestrator/ice-guided-workflow/references/vibes.md`. Từ khó đọc ghi vào `vo.pronunciation`.
   - Đọc thử toàn bộ VO liền mạch không nhìn hình: vẫn phải hiểu được câu chuyện.
5b. **Dễ hiểu (V1.2, bắt buộc):** nói câu hỏi của người xem trong 10 giây đầu; một beat một ý, tối đa một số mới; giải thích thuật ngữ ngay lần đầu; nói thẳng câu trả lời trước punch cuối; bỏ nhánh phụ. Chạy kiểm "xem lần đầu" trong `00-orchestrator/ice-guided-workflow/references/clarity.md`.
5c. **Vui không lố (V1.3, bắt buộc):** viết bản rõ ý và tự nhiên trước, chưa có câu đùa; sau đó chỉ thêm câu đùa ở chỗ nó tự bật ra, theo `00-orchestrator/ice-guided-workflow/references/humor.md`. Câu nào trượt một trong bốn câu kiểm thì cắt.
5d. **Mạch kể (V1.5):** khi viết bài liền mạch, dùng mục B của `00-orchestrator/ice-guided-workflow/references/storycraft.md`; chọn kỹ thuật hợp bài, không cần đủ. Chi tiết thêm vào phải qua Fact Lock.
6. **Quy trình Self-Edit 6 bước:** (1) Kiểm mạch nhân quả → (2) Chuẩn hóa tiếng Việt nói thật & điểm nghỉ → (3) Tinh chỉnh đối thoại/hài/cảm xúc đúng format → (4) So đối chiếu 1–3 mẫu đã duyệt (không sao câu) → (5) Fact Lock với `Kxx` → (6) Chạy `npm run ice -- lint <script.json>` kiểm cảnh báo ngữ cảnh. Cuối cùng đọc to cả bài theo mục 6 của `natural.md`; sửa thêm chữ nào thì làm lại Fact Lock.

## Skill Cộng đồng Hỗ trợ (trong cùng nhóm `03-vietnamese-writing-humanize`)
- Khử mùi AI & văn dịch tiếng Việt: `vietnamizer`, `viet-humanize`, `vi-humanizer-vi`, `vi-translationese-cleaner`, `vi-style-guide`, `vi-grammar-checker`, `vietnamese-writer-skill`, `vietnamese-human-writing`.
- Biên tập tự nhiên quốc tế & đối thoại: `humanizer`, `natural-writing`, `monasprox-humanizer`.

## Tài liệu Tham chiếu
- `references/writing.md`: Chuẩn viết Human-First, self-edit 6 bước, mẫu biên tập trước/sau.
- `references/dna.md`: Content DNA Cung và Cầu & 10 Voice Modes (`V01–V10`).
- `references/character-optional.md`: Hồ sơ nhân vật tùy chọn Cung & Cầu (chỉ đọc khi format dùng nhân vật).

<!-- lessons:start -->
## Bài học bắt buộc (tự sinh từ `lesson confirm`, không sửa tay)
- **[VB01 · script]** Lời đọc liền mạch, câu sau nối ý câu trước, không đổi lượt bằng câu cụt; kết quay lại vật mở đầu và có điểm nhấn _(key loi-lien-mach; bằng chứng E002:10, E002:17)_
- **[VB01 · script]** Không cố nhét bảo hiểm giá; chỉ nhắc khi câu chuyện tự cần. Ưu tiên kể chuyện hàng hóa vui hài đúng concept Cung và Cầu _(key ke-chuyen-hang-hoa-vui; bằng chứng E003:9)_
- **[VB01 · script]** Ý khó nhất phải có một ví dụ đời thường Việt Nam (như vé xe Tết), nói rõ chuyện đang kể là gì ngay đoạn đầu, không dùng thuật ngữ giao dịch trong lời đọc _(key vi-du-doi-thuong; bằng chứng E004:12, E004:14)_
- **[VB06 · script]** Tập hài mở thẳng vào một tình huống cụ thể và ở trong đúng tình huống đó tới hết bài; kiến thức bật ra từ tình huống, không chèn thêm chuyện thời sự bên ngoài _(key mot-tinh-huong-hai; bằng chứng E005:5, E005:10)_
<!-- lessons:end -->
