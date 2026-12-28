# Khung Phát triển Ý & Dễ hiểu (V1.2) — "Hiểu trước, hay sau"

Một script hay nhưng xem xong không hiểu là script hỏng. Mọi vibe, kể cả hài (VB06), phải đi qua khung này ở G1, G2 và G3. Khung dùng để nghĩ và để kiểm; lời đọc phải nghe như người kể chuyện, không lộ khung (`natural.md`). Khung đứng trên vibe: khi giữ chất hài làm người xem khó hiểu, ưu tiên dễ hiểu.

## 1. Năm câu phải trả lời trước khi viết (khối `clarity`)
1. **Câu hỏi của người xem** — câu họ thật sự thắc mắc, nói bằng lời đời thường. VD: "Giá cà phê hạt giảm gần một phần tư, sao ly ngoài quán không rẻ đi?"
2. **Câu trả lời một câu** — người xem phải nói lại được sau khi xem. VD: "Vì tiền hạt chỉ là phần nhỏ trong giá ly; phần lớn là tiền quán."
3. **Chuỗi hiểu 2–5 bước** — mỗi bước một beat, bước sau dựa vào bước trước. VD: giá hạt giảm thật → mỗi ly dùng ít hạt nên chỉ bớt vài trăm đồng → giá ly chủ yếu là mặt bằng, lương, điện → nên giá ly gần như đứng yên.
4. **Số then chốt (tối đa 3, trần 5)** — chỉ những số người xem cần nhớ. Số phụ đưa lên chữ màn hình hoặc bỏ.
5. **Thuật ngữ cần giải thích** — mỗi từ chuyên môn giải thích ngay lần đầu nói ra ("hạt chưa rang, dân trong nghề gọi là cà phê nhân").

## 2. Luật viết để dễ hiểu
- **Nói câu hỏi ra thành lời trong 10 giây đầu.** Hook có thể gây tò mò, nhưng ngay sau hook người xem phải biết video đang trả lời câu gì.
- **Một beat, một ý, tối đa một số mới.** Không đưa quá một con số mới trong một câu.
- **Con số khó hình dung thì có mốc so sánh** (rẻ hơn cái ly nhựa, bằng một bữa sáng...). Số đã dễ hiểu thì thôi.
- **Không dùng khái niệm trước khi giới thiệu.** VD không nói "phần của bạn trong đó" khi người xem chưa biết "phần" là gì.
- **Nối bằng ý trước, bằng từ sau:** câu sau tiếp đúng điều câu trước vừa gợi ra. "Vậy", "Nghĩa là", "Tóm lại" chỉ dùng khi thiếu nó người nghe bị lạc.
- **Nói câu trả lời bằng lời thẳng**, như đang kể, không cần báo trước là "tóm lại", trước câu kết hoặc punch cuối.
- **Hài đặt sau khi đã hiểu**, không đè lên chỗ đang giải thích. Bỏ joke nếu phải giải thích joke. Liều lượng, kiểu hài và ranh giới: `humor.md`.
- **Bỏ chi tiết lạc nhánh** (nghiên cứu nước khác, số năm cũ) nếu không cần để trả lời câu hỏi. Ghi vào phần nguồn thay vì lời đọc.
- **Nhịp:** khi đoạn có số, đọc chậm hơn nhịp vibe khoảng 0,3 âm tiết/giây.

## 3. Kiểm "xem lần đầu" (Cold read, bắt buộc trước G3)
Đọc VO liền mạch như một người chưa biết gì về chủ đề, không nhìn hình, rồi tự trả lời:
1. Video này hỏi gì? (phải trùng câu hỏi ở mục 1)
2. Câu trả lời là gì? (phải trùng câu trả lời một câu)
3. Có chỗ nào phải tua lại mới hiểu không? (từ lạ, số dồn, bước nhảy)
Ghi kết quả vào `qa.notes`; nếu một câu sai → `qa.clarity = false`, sửa rồi kiểm lại.

## 4. Mặc định khuyến nghị
Khi trình G1/G2, phương án `(Recommended)` là phương án **dễ hiểu nhất** trong các phương án đạt chuẩn, không phải phương án lạ hoặc hài nhất. Ghi rõ độ dễ hiểu (`cao`/`trung bình`/`thấp`) cho từng phương án.

## 5. Ca học: E001 "Đi đòi bảy trăm đồng" (VB06)
- Hook mở bằng kết luận ("Phần của bạn trong đó: chưa tới bảy trăm đồng") trước khi người xem biết "phần" là gì; câu hỏi chính "sao ly không rẻ đi" không bao giờ được nói ra.
- 65 giây có khoảng 12 con số trong lời đọc (lint: 12,9 số/phút); có số chỉ xuất hiện ở cuối (hai mươi hai nghìn).
- Có thuật ngữ chưa giải thích ("cà phê nhân", "quy ngược ra hạt") và một nhánh phụ (nghiên cứu Mỹ 2007).
- Nhịp 4,3 âm tiết/giây và hài dày chồng lên phần giải thích.
Bài học: giữ ý tưởng hay, nhưng phải nói câu hỏi trước, giảm số còn 3, giải thích từ lạ, nói thẳng câu trả lời rồi mới punch.
