# Quy chuẩn Rõ – Vui – Không lố (V1.3)

Thứ tự ưu tiên khi viết: **đúng → dễ hiểu và tự nhiên → vui**. Mất cái đứng trước thì bỏ cái đứng sau. Đọc `natural.md` trước, rồi tới `clarity.md`.

> Chất hài của kênh: **người kể tỉnh bơ, tình huống tự buồn cười**. Người xem mỉm cười vì thấy đúng, và nhờ câu đùa mà nhớ được ý.

## 1. Trình tự khi có câu đùa: Rõ → Vui → Đi tiếp
Chỉ áp dụng cho đoạn có câu đùa. Không bắt đoạn nào cũng phải có, và không để các đoạn liền nhau cùng một khuôn.
1. **Rõ:** nói xong ý bằng câu thẳng, dễ hiểu.
2. **Vui:** tối đa một câu đùa ngắn, bật ra từ chính ý vừa nói.
3. **Đi tiếp:** kể tiếp ý sau, chỉ thêm từ nối khi miệng tự bật ra. Không giải thích câu đùa, không đùa chồng.

Hook được phép vui, miễn là câu hỏi của người xem hiện ra trong 10 giây đầu.

## 2. Liều lượng
| Vibe | Mức hài | Số câu đùa trong 60 giây |
|---|---|---|
| VB01, VB10 | 2–3 | 2–3 |
| VB06 | 4 (5 chỉ khi người dùng yêu cầu) | 3–4 |
| VB04, VB05, VB07, VB09 | 1–2 | 1–2 |
| VB02, VB03, VB08, VB11 | 0–1 | 0–1 |

Đây là mức trần để tham khảo, không phải chỉ tiêu. Engine chặn khi vượt 5 câu đùa mỗi 60 giây hoặc quá một câu đùa trong một đoạn. Không có câu đùa hay thì để trống, không cần đủ số.

## 3. Năm kiểu hài được dùng (`type`)
- `nghich-ly` — sự thật tự nó trớ trêu. "Bảy trăm đồng, chưa đủ mua cái ly nhựa đựng nó."
- `quan-sat` — chi tiết đời thường ai cũng gặp. "Và cái ghế bạn đang ngồi."
- `tinh-bo` — nói chuyện nhỏ bằng giọng nghiêm túc. "Tăng lương xong, thứ đầu tiên mình nâng cấp là hóa đơn."
- `an-du` — so sánh giúp hiểu nhanh hơn. So sánh phải đúng cơ chế, không chỉ để vui.
- `callback` — nhắc lại chi tiết đã gài. "Còn bảy trăm đồng kia? Thôi, quán cứ giữ tiền thối."

## 4. Ranh giới
| Giữ | Thành lố / nhảm |
|---|---|
| Đùa về tình huống, về chính mình | Chê người xem, người lỗ, người trồng, nghề nghiệp, vùng miền |
| Một câu ngắn rồi đi tiếp | Kéo dài, đùa chồng đùa, tự cười, tự giải thích |
| Từ ngữ đời thường | Tiếng lóng theo trend, chửi thề, nói tục, chơi chữ gượng |
| Phóng đại nhẹ, ai cũng biết là đùa | Phóng đại làm sai số liệu hoặc gây hiểu nhầm |
| Vật vô tri "có thái độ" một lần | Nhân hóa liên tục ("ví khóc thét", "tiền bay màu") |

**Không đùa** ở: câu trả lời chính, cảnh báo rủi ro, thua lỗ, thiên tai, khó khăn của người trồng. Những chỗ này nói thật, nói gọn.

## 5. Bốn câu kiểm từng câu đùa
1. **Bỏ đi thì ý còn rõ không?** Phải còn. Nếu không, ý đang núp trong câu đùa.
2. **Nó giúp nhớ ý nào?** Ghi vào `serves`. Không trả lời được thì cắt.
3. **Người chưa biết chủ đề có hiểu ngay không?** Phải giải thích mới cười được thì cắt.
4. **Đọc to trước đồng nghiệp hoặc khách hàng có ngượng không?** Có thì cắt.

## 6. Ví dụ với cùng một ý
Ý: giá hạt giảm nhưng mỗi ly chỉ bớt chưa tới bảy trăm đồng.
- **Khô:** "Mức giảm giá nguyên liệu phân bổ trên mỗi đơn vị sản phẩm là không đáng kể."
- **Lố:** "Bảy trăm đồng nha bà con! Ví tôi khóc thét, xỉu ngang xỉu dọc luôn á trời!"
- **Vui nhưng khó hiểu:** "Phần của bạn trong đó: chưa tới bảy trăm đồng." (chưa ai biết "phần" là gì)
- **Đạt:** "Chia phần giảm đó vào một ly, bạn được chưa tới bảy trăm đồng. Chưa đủ mua cái ly nhựa đựng nó."

## 7. Khai báo khi nộp G3 (khối `humor`)
```json
"humor": {
  "level": 3,
  "jokes": [
    {"segment": "SC03", "type": "nghich-ly", "line": "chưa đủ mua cái ly nhựa đựng nó", "serves": "nhớ rằng phần giảm trên mỗi ly rất nhỏ"}
  ]
}
```
`line` là trích nguyên văn trong lời đọc của đoạn đó. Không có câu đùa thì `level: 0`, `jokes: []`. `qa.humor` chỉ được `true` khi mọi câu đùa qua đủ bốn câu kiểm ở mục 5.
