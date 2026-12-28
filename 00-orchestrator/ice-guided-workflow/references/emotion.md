# Thẻ cảm xúc trong lời đọc (V1.9)

Mục tiêu: giọng đọc diễn được cảm xúc của câu chuyện, không đọc đều đều. Thẻ viết trong ngoặc vuông kiểu ElevenLabs v3 (`[excited]`, `[whispers]`, `[laughs]`), lệnh giọng của bộ Edit đọc cùng cú pháp.

**Câu chữ làm phần lớn, thẻ chỉ dẫn cách đọc.** Câu phẳng gắn `[excited]` vẫn nghe phẳng. Nếu bỏ hết thẻ mà không đoán ra cảm xúc thì sửa câu trước, gắn thẻ sau.

## 1. Hai bản lời đọc trong mỗi đoạn
- `text`: lời sạch, không thẻ. Dùng cho phụ đề, kiểm số liệu, so trùng.
- `voice_text`: đúng từng chữ của `text`, chỉ thêm thẻ. Engine chặn nếu lệch một chữ hoặc có thẻ lạ.

```json
"text": "Sao hôm nay chị lấy ít rau thế? Hôm nay tủ lạnh nhà chị nghỉ phép.",
"voice_text": "CAU: [surprised] Sao hôm nay chị lấy ít rau thế?\nCUNG: [pause] [deadpan] Hôm nay tủ lạnh nhà chị nghỉ phép."
```

## 2. Cú pháp
- Thẻ đứng **ngay trước** phần lời nó tác động, có hiệu lực tới thẻ cảm xúc kế tiếp hoặc hết dòng.
- **Mỗi dòng mở bằng một thẻ cảm xúc hoặc cách nói.** Chỉ thẻ nghỉ hoặc phản ứng được đứng trước nó.
- Hai người nói trong một đoạn: xuống dòng, ghi `TÊN:` trùng `speaker` của kịch bản.
- Gộp một cách nói với một cảm xúc khi cần: `[whispers, playful]`. Không gộp hai cảm xúc, vì giọng đọc chỉ giữ cái sau.
- Đổi cảm xúc giữa dòng thì phần lời sau thẻ nên dài từ 4 chữ. Đoạn 1–2 chữ đọc chưa chuẩn.
- Nhấn vài chữ: `[emph]ba mươi nghìn[/emph]`. Chậm vài chữ: `[slow]…[/slow]`. Nghỉ đúng số giây: `[pause 0.7s]`.
- Nên dùng thẻ tiếng Anh. Thẻ tiếng Việt (`[vui]`, `[mỉa]`, `[tỉnh bơ]`, `[hoảng]`…) vẫn nhận.
- Tiếng động (`[footsteps]`, `[thunder]`) và hành động (`[standing]`) không phải thẻ giọng: ghi vào `visual`.

## 3. Bảng thẻ (đầy đủ: `engine/emotion-tags.json`)
| Khi nhân vật… | Thẻ |
|---|---|
| Vui, hào hứng, trêu | `[excited]` `[happy]` `[playful]` `[mischievously]` `[proud]` `[triumphant]` `[hopeful]` |
| Tỉnh bơ, mỉa, tự mãn | `[deadpan]` `[sarcastic]` `[smug]` |
| Bất ngờ | `[surprised]` `[amazed]` `[disbelief]` |
| Hỏi, chưa hiểu | `[question]` `[curious]` `[confused]` |
| Giảng giải, đọng lại | `[explain]` `[thoughtful]` `[peaceful]` |
| Lo, cuống, ngại | `[nervous]` `[hesitant]` `[scared]` `[stressed]` |
| Bực, chê | `[angry]` `[disgusted]` |
| Buồn, hụt | `[sad]` `[let down]` `[bitter]` `[tired]` |
| Cách nói | `[whispers]` `[softly]` `[slowly]` `[rushed]` `[shouts]` `[threatening]` |
| Phản ứng | `[laughs]` `[sighs]` `[gasps]` `[gulps]` `[clears throat]` `[crying]` |
| Khoảng nghỉ | `[slightly pause]` `[pause]` `[long pause]` |

**Thẻ đọc chuẩn nhất, dùng cho khoảnh khắc quan trọng:** `[happy]` `[sarcastic]` `[deadpan]` `[surprised]` `[question]` `[explain]` `[hesitant]` `[scared]` `[angry]` `[sad]` `[whispers]` `[slowly]` `[laughs]` `[sighs]` `[clears throat]`, ba thẻ nghỉ, `[emph]`, `[slow]`.

Các thẻ khác giọng của bộ Edit chỉ đọc gần đúng (`exact: false`):
- `[shouts]` chỉ to hơn, không hét thật. `[crying]` là giọng buồn, không có tiếng khóc. `[gulps]` chỉ là khoảng lặng.
- `[gasps]` chỉ VoiceStudio có tiếng; `[clears throat]` chỉ VieNeu có tiếng. Đừng để ý của câu dựa vào hai tiếng này.
- Thẻ giọng vùng (`[... accent]`) và hát (`[singing]`) không có.

## 4. Cách gắn cho mạnh mà không lố
1. **Vẽ mạch cảm xúc trước.** Mỗi đoạn một cảm xúc chính, cả bài có lên có xuống và **một đỉnh**. Ví dụ: ngạc nhiên → bực → tỉnh bơ → tò mò → giảng giải → đắc thắng → hụt → trầm ngâm.
2. **Tương phản tạo lực.** Muốn câu nào mạnh thì câu ngay trước phải nhẹ hoặc im. Hai người nói thì hai cảm xúc khác nhau: Cầu cuống, Cung tỉnh.
3. **Cảm xúc đi theo sự việc.** Đổi thẻ khi nhân vật vừa biết điều mới, không đổi cho đỡ chán.
4. **Câu đùa:** `[pause]` rồi `[deadpan]`. Người kể không cười hộ người nghe.
5. **Đoạn giải thích và con số:** `[explain]` hoặc `[curious]`, đọc chậm, không gào, không cười.
6. **Rủi ro, thua lỗ, khó khăn của người khác:** `[thoughtful]`, `[softly]` hoặc `[sad]`; không `[sarcastic]`, không `[laughs]`.
7. **Dấu câu cùng phe với thẻ:** `…` để ngập ngừng, `?!` để không tin nổi, câu ngắn khi hoảng, câu dài khi kể.
8. **Liều lượng:** thường 1–2 thẻ mỗi đoạn, quá 3 là vụn. Cười, thở dài tối đa khoảng 3 lần mỗi phút. `[shouts]`, `[crying]` tối đa một lần mỗi tập.

## 5. Bảng màu theo vibe
| Vibe | Thẻ nền | Thẻ điểm nhấn | Tránh |
|---|---|---|---|
| VB01 | `[curious]` `[explain]` | `[surprised]` `[deadpan]` `[playful]` | `[shouts]` `[crying]` |
| VB02 | `[thoughtful]` `[slowly]` | `[amazed]` `[softly]` | `[playful]` `[laughs]` |
| VB03 | `[softly]` `[thoughtful]` | `[sad]` `[hopeful]` `[sighs]` | `[sarcastic]` `[laughs]` |
| VB04 | `[explain]` `[curious]` | `[disbelief]` `[threatening]` | `[crying]` |
| VB05 | `[curious]` `[whispers]` | `[long pause]` `[surprised]` | `[laughs]` |
| VB06 | `[deadpan]` `[playful]` | `[scared]` `[angry]` `[smug]` `[let down]` | `[crying]` thật |
| VB07 | `[explain]` `[curious]` | `[amazed]` | `[whispers]` kéo dài |
| VB08 | `[hopeful]` `[thoughtful]` | `[proud]` `[softly]` | `[shouts]` |
| VB09 | `[explain]` `[curious]` | `[surprised]` `[rushed]` | `[laughs]` `[sighs]` |
| VB10 | `[happy]` `[playful]` | `[sighs]` `[let down]` | `[threatening]` |
| VB11 | `[thoughtful]` `[slowly]` | `[amazed]` `[sad]` | `[playful]` |
| VB12 | Theo concept | Theo concept | |

Đây là gợi ý. Mẫu đã duyệt (`learn-context` → `vibe_stats.emotion_tags`) đứng trên bảng này.

## 6. Kiểm trước khi trình G3
1. Bỏ hết thẻ rồi đọc `text`: vẫn đoán đúng cảm xúc từng đoạn?
2. Đọc to `voice_text` theo thẻ: có chỗ nào diễn quá so với chuyện đang xảy ra?
3. Nhìn dòng "Mạch cảm xúc" trong bản `review`: có lên xuống, có một đỉnh?
4. `lint` không báo thẻ lạ, đổi cảm xúc quá dày, hay nhiều đoạn liền cùng một cảm xúc.

## 7. Đầu ra cho bộ Edit
- `voice-tagged.txt`: lời có thẻ, mỗi dòng một câu, thoại có `cau:` / `cung:` ở đầu. Dùng cho `npm run voice -- run --script`, hoặc chép sang ElevenLabs v3.
- `voice-tagged-vi.txt`: cùng lời, thẻ đổi sang bộ thẻ tiếng Việt gốc. Dùng khi lệnh giọng báo thẻ lạ.
- `voiceover.txt`, `voice-script.txt`: lời sạch, dùng cho phụ đề và người đọc.
