---
name: ice-production-handoff
description: Đóng gói script + voice over đã duyệt G3 (ice-handoff-3 - script.md, voiceover.txt, voice-script.txt, scenes.json, voice-cues.json, video-edit-brief.json, manifest SHA-256) và chép thẳng vào 00-intake/script/ của dự án trong video-skills-suite bằng lệnh handoff.
---

# Đóng Gói & Bàn Giao Sang Bộ Edit (`ice-production-handoff`)

## Khi nào sử dụng
- **Chỉ sau khi người dùng duyệt G3 (`APPROVED_SCRIPT_ONLY`).** Không sửa một chữ lời đọc hay ghi chú khi export.

## Bước 1 — Export
```powershell
npm run ice -- export <ID>
```
Gói trong `ice-workspace/projects/<ID>/exports/script-vNNN/` (bất biến):
1. `script.md` — bản đọc cho người duyệt và editor: timecode, VO, chữ lớn, ý đồ hình, cách đọc, VO liền mạch.
2. `voiceover.txt` — lời đọc sạch.
3. `voice-script.txt` — mỗi đoạn một dòng, dùng thu giọng / `vieneu-tts-voice`.
   `voice-tagged.txt` — lời có thẻ cảm xúc cho lệnh giọng; `voice-tagged-vi.txt` — cùng lời, thẻ tiếng Việt dự phòng.
4. `scenes.json` — cảnh `voiceText` / `headline` / `visualIntent` / `delivery` / mốc giây, để editor chép sang `episode.json`.
5. `voice-cues.json`, `video-edit-brief.json` (schema `ice-handoff-3`, có `vibe`, khối `voice`), `final-script.md`, `research.md`, `platform-copy.md`, `manifest.json` (SHA-256).
Bản dựng chi tiết (nếu có `production`): thêm `production-script.md`, `shot-list.csv` (schema `ice-handoff-2`).

## Bước 2 — Handoff vào bộ Edit
1. Hỏi người dùng bằng nút: tên dự án Edit và hướng edit (đề xuất: hai nhân vật Cung & Cầu ở mọi vibe → `cartoon-edutainment` hoặc `editorial-mascot`; TVC, giới thiệu sản phẩm một người kể → `youtube-hyperframes`; VB02/VB11 → `youtube-hyperframes`, hoặc `3d-cinematic` thêm `--style cel-story-3d-viet` nếu muốn hoạt hình 3D; VB09 → `remotion-social`; có người quay → `talking-head-vi`).
2. Nếu dự án chưa có, đưa lệnh (người dùng hoặc phiên Edit chạy): `npm run edit -- pipe:new --name <du-an> --track <huong-edit>`.
3. Chép gói:
   ```powershell
   npm run ice -- handoff <ID> --project <du-an> [--force]
   ```
   File vào `video-skills-suite/projects/<du-an>/00-intake/script/` với tiền tố `<ID>-`. Không ghi đè nếu không có `--force`. Vị trí bộ Edit được tự tìm; chưa thấy thì chạy `node install.mjs --video-suite "<đường dẫn>"`.
4. Trả cho người dùng: đường dẫn, danh sách file, lệnh tiếp theo `npm run edit -- pipe:intake --project <du-an>`. Nhạc nền do bộ Edit làm sau khi có bảng cảnh, theo gợi ý `nhạc:` trong `delivery`; không chạy `bgm:gen` ngay sau intake vì lúc đó chưa có cảnh của tập.
   Đọc giọng có cảm xúc: `npm run edit -- voice check --script projects/<du-an>/00-intake/script/<ID>-voice-tagged.txt --config <voice.json>`, đạt thì đổi `check` thành `run` và thêm `--out projects/<du-an>/03-audio-voice/voice.wav`. Báo thẻ lạ thì dùng `<ID>-voice-tagged-vi.txt`.
5. Nhắc: `APPROVED_SCRIPT_ONLY` chưa phải video đã duyệt; bộ Edit lo hình, nhạc, SFX, phụ đề, Demo v1.

## Skill hỗ trợ nội bộ
- `caveman-compress`: chỉ nén ghi chú kỹ thuật nội bộ; **không** dùng cho kịch bản, lời đọc, phụ đề.

## Tài liệu tham chiếu
- `references/handoff.md`: quy chuẩn đóng gói, legacy/silent/F15.
- `../../04-spoken-and-production-script/ice-production-script/references/script-vo.md`: contract script + VO.
