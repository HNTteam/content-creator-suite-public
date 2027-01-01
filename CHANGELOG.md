# Chưa phát hành — 2026-12-31
Khớp với bộ Edit có ba cổng duyệt và nhạc theo kịch bản:
- `delivery` có mẫu thống nhất cho gợi ý nhạc: `; nhạc: <cụm ngắn>` và `; ngắt nhạc trước: "<từ>"`. Không đưa vào `voice_text`.
- Bàn giao không còn gọi `bgm:gen` ngay sau intake; bộ Edit chạy khi đã có bảng cảnh.
- Bảng hướng edit dùng đúng tên hướng của bộ Edit; `cel-story-viet` là phong cách của `3d-cinematic`.
- Master prompt có nhánh cho TVC và video một người kể ngoài kênh.
- `topic:keywords`: người xem đang gõ gì trên YouTube và Google, gom theo ý định (miễn phí, không có số lượt tìm); skill `topic-keywords` dùng kết quả cho câu hỏi ở G1 và gói đăng sau G3.
- `vo:preview`: nghe thử đoạn đầu trước khi duyệt G3, đọc bằng bộ Edit, không đổi trạng thái cổng.
- **Biết trước bộ Edit dựng được gì:** `edit:styles -- "<mô tả>"` hỏi danh mục phong cách của bộ Edit (không có bộ Edit thì dùng bản chụp `engine/edit-styles.json`). `ice edit-style` ghi lựa chọn; tập mới phải chọn hoặc ghi "để sau" mới duyệt được G1.
- Phong cách đi theo tập: G2 và `lint --id` báo chỗ khó dựng (`edit_fit`, kèm cách sửa), gói xuất có `edit_style` và đúng khung hình, `handoff` dừng khi dự án Edit khác hướng.
- Bài học từ phòng Edit lọc ý trùng và ưu tiên phong cách đang chọn.
- `clean`: liệt kê bản nháp, file nghe thử, kết quả tra cứu quá 7 ngày; `--apply` mới chuyển vào thùng chờ.
- Lệnh `npm run -s next -- <ID>` in đúng cổng đang dở, luật và file cần đọc (đã tính `private/`), thay cho việc nạp cả bộ tài liệu. Có bản master prompt ngắn; `AGENTS.md` rút gọn.

# 1.11.1 — 2026-12-28
Khớp với bộ Edit 4.9.0:
- `--with-edit` gặp bộ Edit tải dở hoặc chưa cài xong thì cài tiếp, không coi là đã có.
- Thư mục cha có dấu cách hay tiếng Việt đều được; chỉ cần đường dẫn ngắn.
- Thêm cách bắt đầu từ bộ Edit (`setup.cmd --with-content`), cách cập nhật và chuyển dự án dựng sang máy mới.

# 1.11.0 — 2026-12-28
Đưa link cho AI Agent là tự cài, tự cập nhật.
- **`AGENT-SETUP.md`, `setup.cmd`, `setup.sh`:** một lệnh cho cả cài mới và cập nhật, dòng cuối luôn là `KẾT QUẢ: …`. `--with-edit` tải và cài kèm bộ Edit.
- **`npm run update` / `cap-nhat.cmd`:** kéo bản mới, giữ `private/`, `ice-workspace/`, luật tự học; file tự sửa được cất vào `_cap-nhat-sao-luu/`.
- **Skill cộng đồng tự cập nhật trở lại** từ link GitHub của tác giả, in và ghi lại nguồn cùng commit vừa đổi. Tắt: `--no-auto-sync`.
- **`examples/`:** một tập mẫu hoàn chỉnh qua đủ ba cổng. Hướng dẫn chuyển dự án sang máy mới.
- Vị trí bộ skill ghi ở `~/.editor-suites.json`. Cài vào workspace khác chỉ sửa đúng khối của bộ Content trong `AGENTS.md`, `CLAUDE.md`.
- Test chạy song song.

# 1.10.2 — 2026-12-28
Chỉ sửa hướng dẫn cài (`CAI-DAT-TU-GITHUB.md`):
- Bộ Edit cài bằng `install.cmd --yes`, không kèm `--offline`, để tải đủ các skill ghim không nằm trong kho.
- Thêm cách xử lý cho máy đã cài từ kho riêng cũ.

# 1.10.1 — 2026-12-28
- Cài đặt và kiểm tra cập nhật không còn làm đổi file nằm trong git, nên không chặn `git pull --ff-only`: `AGENTS.md`, `CLAUDE.md` giống nhau trên mọi máy; giờ kiểm tra skill gần nhất chuyển sang `.sync-state.json` (git bỏ qua).
- Skill cộng đồng không còn tự kéo về khi cài hay khi chạy `npm run ice`; bản mới về cùng `git pull`. Muốn tự kéo: cài với `--auto-sync` hoặc đặt `"autoSync": true` trong `workspace.local.json`.
- `lessons-sync` giữ các bài học đi kèm bộ skill trên máy mới; bài học bị `revoke` vẫn được gỡ.

# 1.10.0 — 2026-12-28
Bản chuẩn bị cho kho công khai.
- **Bản riêng `private/`:** định hướng kênh nằm ngoài kho; file trong kho thành bản mẫu chung. AI đọc `private/<cùng đường dẫn>` trước. `doctor` báo có hay không có bản riêng.
- **Giấy phép:** thêm `THIRD_PARTY_NOTICES.md` và file giấy phép cho từng skill cộng đồng.
- **Bỏ nội dung của người khác:** `corpus/` và `research/` của `viet-humanize`. `sources.registry.json` có `exclude` nên `skills:sync` không kéo về lại; khi đồng bộ cũng giữ file giấy phép.
- **`npm run publish:public`:** đăng bản sạch lên kho công khai thành một commit, chặn file riêng, khóa bí mật và email cá nhân.
- Viết lại README và `CAI-DAT-TU-GITHUB.md`; Master Prompt dùng được cho mọi kênh. Bỏ tài liệu đời đầu trong `docs/`, `evals/`.

# 1.9.2 — 2026-12-28
- Viết lại `MASTER_PROMPT_VI.md`: gộp đủ các bản 1.2–1.9, tách bước viết thành lời sạch → chia đoạn → gắn thẻ → kiểm; làm tiếp được tập dở; hai vai Cung và Cầu dùng từ hợp vùng giọng; bảng tra đủ 12 vibe.

# 1.9.1 (engine 1.7.1) — 2026-12-27
- Danh sách thẻ khớp với `tags.json` của lệnh giọng bộ Edit; ghi rõ thẻ đọc chuẩn và thẻ gần đúng. Thêm `[startled]`, `[question]`, `[anxious]`, `[chuckles]`.

# 1.9.0 (engine 1.7.0) — 2026-12-27
Thẻ cảm xúc kiểu ElevenLabs v3 trong lời đọc.
- Mỗi đoạn có thêm `voice_text`: đúng lời của `text` cộng thẻ như `[curious]`, `[deadpan]`, `[laughs]`. `text` vẫn sạch cho phụ đề. Engine chặn thẻ lạ, lời bị lệch, dòng không có thẻ mở đầu.
- `references/emotion.md` (cách gắn, bảng màu theo vibe) và `engine/emotion-tags.json` (danh sách thẻ).
- `review` in mạch cảm xúc cả bài; `lint` báo thẻ dày, đều đều, cười quá nhiều; `vibe_stats` học thẻ từ bản đã duyệt.
- Gói bàn giao thêm `voice-tagged.txt` và `voice-tagged-vi.txt`. Một đoạn có thể có hai người nói (`CUNG: ...`).
- Bản đã duyệt trước V1.9 vẫn export được.

# 1.8.0 (engine 1.6.0) — 2026-12-24
Đặt thư mục ở đâu cũng dùng được, cài đặt tự động.
- `scripts/lib/paths.mjs`: tự nhận vị trí bộ Content, tự tìm bộ Edit và Python. Bỏ đường dẫn ghi cứng trong Master Prompt và tài liệu.
- Đổi chỗ thư mục: `npm run ice` và `npm run clone:sample` tự nối lại liên kết.
- `install.cmd` mới, `install.ps1` / `install.sh` tự cài Node; `install.mjs` tự cài Python, Git, yt-dlp nếu thiếu (`--skip-system` để bỏ qua), sửa liên kết gãy, chạy doctor khi xong. Thêm `--video-suite`, `--relink`.
- `npm run edit -- <lệnh>`: gọi lệnh bộ Edit không cần biết vị trí. `npm test` dùng đúng Python đã tìm thấy.

# 1.7.0 (engine 1.5.0) — 2026-12-23
Hướng mới `clone-video-mau`: clone script từ video mẫu (`clone-video.md`).
- `npm run clone:sample -- <ID> --video <file|link>`: tách lời bằng faster-whisper của bộ Edit, đo nhịp, chụp bảng khung hình; hoặc `--transcript` khi đã có lời. Link cần `yt-dlp`.
- Ba kiểu: `cong-thuc` (mặc định), `cung-chu-de`, `ban-cua-minh` (cần xác nhận quyền).
- Engine: lệnh `sample`, `clone-check`; tập có mẫu thì G3 bắt buộc khối `clone` và chặn khi trùng từ 12 tiếng liền hoặc quá 12% cụm 5 tiếng. Tập không có mẫu không đổi gì.

# 1.6.0 (engine 1.4.0) — 2026-12-22
Thêm `storycraft.md`: tám kỹ thuật kể chuyện cho script ngắn, chắt lọc và viết lại từ `jtydhr88/screenwriting-skills`. Mục A dùng ở G2, mục B dùng ở G3. Không cài 27 skill gốc, không đổi engine hay JSON.

# 1.5.0 (engine 1.4.0) — 2026-12-22
Văn tự nhiên mà dễ hiểu là đích đến (`natural.md`); `clarity.md` và `humor.md` là công cụ kiểm, không phải khuôn cho từng đoạn.
- Viết: kể trọn bài trước, chia đoạn sau; nối bằng ý thay vì "Vậy/Tóm lại"; liều câu đùa là mức trần, không phải chỉ tiêu; mốc so sánh chỉ khi số khó hình dung.
- QA: Hard Gate 11 gồm `qa.native_voice` + `qa.clarity`, đọc to cả bài trước G3; Rubric "Tiếng Việt tự nhiên" 10 → 15, "Đúng DNA và vibe" 15 → 10.
- `lint` gợi ý thêm: từ văn viết, từ nối mở câu lặp nhiều, câu cụt liên tiếp. Chỉ là gợi ý, không chặn nộp. Không đổi cấu trúc JSON.

# 1.4.0 (engine 1.3.0) — 2026-12-22
Quy chuẩn rõ, vui, không lố (`humor.md`): đúng → dễ hiểu → vui; công thức Rõ → Vui → Đi tiếp; liều lượng theo vibe; 5 kiểu hài; ranh giới; bốn câu kiểm. Engine bắt buộc khối `humor` và `qa.humor` khi nộp G3 (tối đa một câu đùa mỗi đoạn, 5 câu mỗi 60 giây); `lint` báo cụm dễ nhảm; QA thêm Hard Gate 12. Bản đã duyệt trước đó vẫn export được.

# 1.3.0 (engine 1.2.0) — 2026-12-22
Dễ hiểu đứng trên vibe, sau góp ý về bản E001 cà phê (hay nhưng xem xong khó hiểu).
- Khung `clarity.md`: câu hỏi người xem, câu trả lời một câu, chuỗi hiểu 2–5 bước, tối đa 3–5 số then chốt, giải thích thuật ngữ, kiểm "xem lần đầu"; ca học E001.
- Engine: nộp G2 bắt buộc `clarity` mỗi hướng kể (có `ease`); nộp G3 bắt buộc `clarity` + `qa.clarity`. `review` in khung dễ hiểu lên đầu. Bản cũ vẫn export.
- `lint` báo mật độ số > 8 số/phút. `golden --revoke` để bỏ mẫu chuẩn.
- Phương án `(Recommended)` ở G1/G2 là phương án dễ hiểu nhất. VB06 hạ nhịp còn 3,8–4,3 âm tiết/giây; đoạn có số đọc chậm thêm 0,3.
- QA thêm Hard Gate 11 (dễ hiểu); Rubric thêm "Dễ hiểu 15".

# 1.2.0 (engine 1.1.0) — 2026-12-22
Tập trung đầu ra cuối là **script + voice over đúng vibe** cho bộ Edit.
- `deliverable: "script-vo"` (template `script-vo.json`): lời đọc viết cho tai, chữ lớn ≤ 10 chữ, ý đồ hình, cách đọc từng đoạn, khối `vo` (voice khớp hướng kể, tone, pace, mã giọng, cách đọc từ khó). Bản dựng chi tiết `production` thành tùy chọn.
- Export `ice-handoff-3`: `script.md`, `voiceover.txt`, `voice-script.txt`, `scenes.json`, `voice-cues.json`, `video-edit-brief.json`. Lệnh `handoff <ID> --project <du-an>` chép vào `video-skills-suite/projects/<du-an>/00-intake/script/`.
- Bảng `vibes.md`: VB01–VB12 → nhịp âm tiết/giây, độ dài câu, kiểu hook, kiểu kết, mức hài, voice gợi ý. G2 thêm 2 câu VO đọc thử mỗi phương án.
- Vòng tự học: `learn-suggest`, `lessons-sync` (tự ghi luật vào khối "Bài học bắt buộc" của SKILL.md + `ice-workspace/LESSONS.md`), `golden`, `learn-context` thêm `vibe_stats` và bài học lời/giọng từ phòng Edit.
- `lint`: cảnh báo nhịp đọc (> 4,5 hoặc < 2,8 âm tiết/giây), chữ lớn quá 10 chữ, chữ số trong lời đọc.
- Hướng nội dung mới: `vo-polish`, `script-vo-handoff` (thay `vietnamese-humanize-polish`, `production-script-handoff`).

# 1.0.2 — 2026-12-17
Video production script bắt buộc trước G3: cast, bối cảnh, từng beat/shot, timecode, hành động, camera, âm thanh, phụ đề, asset và continuity. Preview review, export Markdown/CSV/voice cues, schema handoff-2; legacy export không sửa bản duyệt cũ. F15 không đổi.

# 1.0.1 — 2026-12-17
G1 direct brief option B, explicit intake routing, single-topic template, original brief and constraints in revision, no mandatory trend discovery for direct brief, backwards compatible trend topic validation.

# 1.0.0 — 2026-12-17
Initial independently authored skill release: 10 pillars, optional character profile, 15 formats, three gates, evidence ledger, human-first writing, local revision/check/export/cache/lint, installers and test suite. Agent pilot and token benchmark remain open.

## 1.0.3
- Feedback retrieval across projects by profile, stage and format; durable event references, confirmed/revoked lessons, approved sample pointers.
- Mandatory feedback capture and retrieval at each gate/resume; no automatic DNA or approval changes.

## 1.0.4
Smart guided workflow, scoped discovery, CORE-first, vibe routing, scope contract, selection learning, vibe-filtered memory. Legacy projects retained.
