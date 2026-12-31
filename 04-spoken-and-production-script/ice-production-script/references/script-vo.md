# Script + Voice Over (deliverable `script-vo`) — V1.1

Mục tiêu: bản G3 chỉ cần **lời đọc đúng vibe + ý đồ hình tối thiểu** để bộ Edit (`video-skills-suite`) dựng. Không viết cast bible, bối cảnh, góc máy, asset, continuity; phần đó là việc của phòng Edit. Chỉ dùng `production` (ice-production-1) khi người dùng yêu cầu rõ bản dựng chi tiết.

## Contract JSON (`engine/templates/script-vo.json`)
Cấp script:
- `deliverable: "script-vo"`, `vibe` (VBxx đã duyệt), `scope_check`, `hook` (nguyên văn G2), `format`, `cast_mode`.
- `vo`: `voice` (trùng Vxx của hướng kể), `tone`, `pace` (theo `vibes.md`), `tts_voice` (mã giọng cố định nếu đã có trong BRAND_SYSTEM của bộ Edit, có thể để trống), `pronunciation` (danh sách "từ: cách đọc", VD "MXV: em-ích-vê").

- `clarity` (V1.2): `question`, `answer`, `steps`, `key_numbers` (≤ 5), `terms`. Xem `00-orchestrator/ice-guided-workflow/references/clarity.md`. `review` in khối này lên đầu bản duyệt.

- `humor` (V1.3): `level` 0–5, `jokes` gồm `segment`, `type`, `line`, `serves`. Xem `humor.md`.

Từng segment (một nhịp/beat, thường 3–10 giây):
- `id`, `speaker` (NARRATOR/HOST/tên vai; NONE nếu không lời), `seconds`, `beat` (Hook / Tình huống / Giải mã / Kết nối chủ đề kênh / Đọng lại...).
- `text`: **lời đọc nguyên văn**, viết đúng như miệng đọc: số viết thành chữ khi đọc ("ba phẩy năm phần trăm"), không viết tắt, không ký hiệu. Đoạn đầu bắt đầu bằng đúng hook đã duyệt.
- `voice_text` (V1.9): `text` + thẻ cảm xúc kiểu ElevenLabs (`[curious]`, `[deadpan]`, `[laughs]`). Lời phải trùng `text` từng chữ. Xem `emotion.md`.
- `on_screen`: chữ lớn trên hình, tối đa 10 chữ (bộ Edit giới hạn 6–10 chữ lớn/khung). Số trên hình giữ chữ số và phải khớp Claim Ledger.
- `visual`: ý đồ hình một câu (hình gì, so sánh gì, biểu đồ gì). Không viết "hình minh họa phù hợp".
- `delivery`: cách đọc (tông, nhấn, nghỉ). Có thể thêm gợi ý nhạc ở cuối, đúng mẫu:
  - `; nhạc: <cụm ngắn>` chỉ ở đoạn đổi không khí, 2–4 lần mỗi tập. Cụm nên có một từ bộ Edit hiểu được: mộc mạc, căng thẳng, dí dỏm, công nghệ, giải thích, ấm áp, bí ẩn, kịch tính, buồn, tươi sáng.
  - `; ngắt nhạc trước: "<từ trong lời>"` ở câu chốt hài.
  - VD: `Tỉnh bơ, nghỉ trước câu cuối; nhạc: dí dỏm; ngắt nhạc trước: "nghỉ phép"`. Không viết gợi ý nhạc vào `voice_text`: lệnh giọng sẽ báo thẻ lạ.
- `claim_ids`: các `Kxx` mà đoạn dùng.

## Đầu ra sau export (`ice-handoff-3`)
- `script.md`: bản đọc cho người duyệt và editor (timecode, VO, chữ lớn, ý đồ hình, cách đọc, VO liền mạch).
- `voiceover.txt`: lời đọc sạch, cách đoạn.
- `voice-script.txt`: mỗi đoạn một dòng (cùng dạng `voice-script.txt` của bộ Edit, dùng để thu/TTS).
- `voice-tagged.txt`: lời có thẻ cho lệnh `npm run voice` của bộ Edit (thoại có `cau:` / `cung:`); `voice-tagged-vi.txt`: bản dự phòng dùng thẻ tiếng Việt.
- `scenes.json`: danh sách cảnh `voiceText`, `voiceTagged`, `headline`, `visualIntent`, `delivery`, mốc giây; editor chép sang `episode.json` của hướng edit.
- `voice-cues.json`, `video-edit-brief.json`, `final-script.md`, `research.md`, `platform-copy.md`, `manifest.json` (SHA-256).

## Trình duyệt G3
`npm run ice -- review <ID>` in toàn bộ bản script-vo. Trình nguyên văn cho người dùng, kèm QA và nguồn. Sửa một chữ cũng cần revision G3 mới.
