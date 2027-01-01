# Sổ tay Vận hành Hệ thống Content Creator Suite (Script + Voice Over)

> **Đích đến:** đầu ra cuối của bộ Content chỉ là **script + voice over đúng vibe và hướng nội dung đã chọn** (gói `ice-handoff-3`), bàn giao vào `00-intake/script/` của dự án trong bộ Edit (`video-skills-suite`, tự tìm vị trí). Hình, nhạc, SFX, phụ đề, render là việc của bộ Edit.

> Tài liệu chuẩn duy nhất bằng **Tiếng Việt** giúp mọi AI Agent (Antigravity, Claude Code, Codex, Cursor) vận hành bộ **Content Creator Suite** (7 bộ phận rõ ràng, 42 skill chuyên biệt, hồ sơ kênh mặc định **Cung và Cầu**, thay được bằng bản riêng trong `private/`, 15 nguồn GitHub tự động đồng bộ, 3 cổng duyệt G1/G2/G3).

---

## I. Nguyên tắc Cốt lõi
1. **Phân tách rõ ràng theo 7 bộ phận (không nhồi nhét):** Thay vì gộp 15 file reference vào một skill `hct-ice` duy nhất, toàn bộ năng lực được tách thành **10 skill ICE nội bộ theo từng công đoạn** + **30 skill cộng đồng chọn lọc từ 14 repo GitHub** (và 1 repo tham khảo phương pháp nghiên cứu = đủ 15 nguồn từ `docs/SOURCES.md`).
2. **Nạp theo đúng công đoạn:** Luôn khởi động bằng `00-orchestrator/content-pipeline-router` → chọn đúng 1 trong 6 hướng trong `pipeline.config.json` → chỉ nạp các skill thuộc cổng duyệt đang làm.
3. **Human-First Vietnamese & DNA Cung và Cầu:** Tiếng Việt nói thật, thông minh không hàn lâm, hài hước không lố, sâu sắc không dạy đời. **Cấm áp dụng nén Caveman lên kịch bản/thoại/phụ đề.**
4. **3 Cổng Duyệt Bắt buộc (Approval-First) + Giao diện Click chuột:**
   - **G1 (`topic`):** Chốt chủ đề / phạm vi / vibe (`CORE → EXTENDED → EXPLORER` hoặc Brief riêng `G1-B`).
   - **G2 (`direction`):** Chốt 1 trong 2–4 hướng kể (`H01–H04`), hook nguyên văn, Format (`F01–F15`), Voice (`V01–V10`), dựa trên Claim Ledger đã kiểm chứng.
   - **G3 (`script`):** Duyệt script + voice over theo timecode (`deliverable: script-vo`: lời đọc nguyên văn, thẻ cảm xúc, chữ lớn ≤ 10 chữ, ý đồ hình, cách đọc, khối giọng) + đạt 12/12 Hard Gates & Rubric >= 90/100. Bản dựng chi tiết `ice-production-1` chỉ khi người dùng yêu cầu.
   - Sau G3 mới mở khóa `export` gói `ice-handoff-3` (`APPROVED_SCRIPT_ONLY`) và `handoff <ID> --project <du-an>` sang bộ Edit.
   - **Vibe khóa giọng:** chọn VB01–VB12 ở G1; viết VO theo `00-orchestrator/ice-guided-workflow/references/vibes.md`.
5. **Bản riêng đứng trước bản mẫu:** trước khi đọc một file tham chiếu, kiểm tra `private/<cùng đường dẫn>`; có thì đọc file đó thay cho file trong kho. `private/` không lên GitHub.
6. **Skill cộng đồng tự cập nhật:** khi cài và khi chạy `npm run ice` (cooldown 60 phút), hệ thống kiểm tra các link GitHub trong `sources.registry.json`, kéo bản mới, in nguồn và commit vừa đổi, ghi vào `.sync-log.txt`; mất mạng thì dùng bản đang có. Tắt: `node install.mjs --no-auto-sync`.
7. **Cập nhật chính bộ skill:** `npm run update` (không dùng `git pull`). Giữ `private/`, `ice-workspace/` và luật tự học của máy. Cài hoặc cập nhật bằng một link: `AGENT-SETUP.md`.

---

## II. Bản đồ Chi tiết 7 Bộ phận (42 Skill)

### `00-orchestrator` — Điều phối Trung tâm (2 skill)
- `content-pipeline-router`: Bộ não chọn 1 trong 6 hướng nội dung và gọi đúng skill theo công đoạn.
- `ice-guided-workflow`: Smart Guided Workflow V1.0.4, Content DNA Cung & Cầu (`VB01–VB12`), scope check và hợp đồng lệnh CLI `engine/ice.py`.

### `01-research-and-strategy` — Săn Trend, Tự động Research & Nghiên cứu Sâu (10 skill)
- **Nội bộ ICE:** `ice-trend-radar` (G1-A/G1-B, 10 tuyến C01–C10, 15 trụ cột, lọc 23/30), `ice-auto-research-radar` (quét trực tiếp khi gọi qua `npm run research:scan` từ 6 luồng Google News Hàng hóa/MXV + 5 kênh YouTube quốc tế, lọc 4 Luật Thép theo ba lớp A/B/C của kênh, chọn & duyệt bài bằng nút click chuột `ask_question`), `ice-deep-research` (Evidence-First, bảng nguồn `Sxx`, Claim Ledger `Kxx`).
- **Đồng bộ GitHub:**
  - `coreyhaines31/marketingskills`: `mkt-content-strategy`, `mkt-copywriting`, `mkt-copy-editing`, `mkt-social`.
  - `charlie947/social-media-skills`: `social-niche-research`, `social-content-matrix`, `social-analytics-dashboard`.
  - *(Tham khảo phương pháp)* `orchestra-research/AI-research-SKILLs` (không cài hàng loạt skill ML).

### `02-hooks-and-creative` — Sáng tạo Hook, Hướng kể, Đối thoại & Hài hước (9 skill)
- **Nội bộ ICE:** `ice-creative-direction` (G2: 2–4 góc kể & hook nguyên văn, 15 Format `F01–F15`, 10 Voice `V01–V10`, Story Library 15 kiểu).
- **Đồng bộ GitHub:**
  - `charlie947/social-media-skills`: `social-hook-generator`, `social-voice-builder`, `social-reels-scripting`, `social-post-writer`, `social-post-scorer`.
  - `jwynia/agent-skills`: `story-dialogue`, `story-joke-engineering`, `story-voice-analysis`.

### `03-vietnamese-writing-humanize` — Viết & Khử Mùi AI Tiếng Việt Tự Nhiên (12 skill)
- **Nội bộ ICE:** `ice-human-writing` (Human-First Vietnamese, Self-Edit 6 bước, Fact Lock, DNA Cung & Cầu, hồ sơ nhân vật tùy chọn).
- **Đồng bộ GitHub (8 repo chuyên sâu Humanizer & Tiếng Việt):**
  - `blader/humanizer` → `humanizer`
  - `finolabs/vietnamizer` → `vietnamizer`
  - `vophuthinh/natural-writing` → `natural-writing`
  - `monasprox/humanizer` → `monasprox-humanizer`
  - `cuongducle/viet-humanize` → `viet-humanize`
  - `longhang2004/vietnamese-humanizer` → `vi-humanizer-vi`, `vi-grammar-checker-vi`, `vi-style-guide-vi`, `vi-translationese-cleaner-vi`
  - `thanhan-a17/vietnamese-writer-skill` → `vietnamese-writer-skill`
  - `Seastorm136/vietnamese-human-writing-skill` → `vietnamese-human-writing`

### `04-spoken-and-production-script` — Văn nói & Kịch bản Dựng Video G3 (4 skill)
- **Nội bộ ICE:** `ice-production-script` (V1.1: Script + Voice Over `script-vo` — lời đọc viết cho tai, thẻ cảm xúc `voice_text`, chữ lớn, ý đồ hình, cách đọc, khối `vo`; bản dựng chi tiết `ice-production-1` là tùy chọn).
- **Đồng bộ GitHub:**
  - `ThomasPraun/spoken-script` → `spoken-script`
  - `SterlingChin/video-production-skills` → `video-production`, `video-scriptwriter`

### `05-qa-and-editorial-memory` — Kiểm duyệt QA & Bộ nhớ Học Biên tập (2 skill)
- `ice-editorial-qa`: 12 Hard Gates không bù điểm, Rubric 100 (>= 90 mới trình G3), kiểm tra lint ngữ cảnh.
- `ice-editorial-memory`: Vòng tự học V1.1 (`feedback` → `learn-suggest` → `lesson confirm/revoke` tự ghi luật vào SKILL.md qua `lessons-sync` → `golden`; `learn-context` kèm `vibe_stats` và bài học lời/giọng từ phòng Edit).

### `06-handoff-and-efficiency` — Bàn giao Phòng Edit & Tối ưu Nội bộ (2 skill)
- `ice-production-handoff`: Xuất gói `ice-handoff-3` (`script.md`, `voiceover.txt`, `voice-script.txt`, `scenes.json`, `voice-cues.json`, `video-edit-brief.json`, `manifest.json` SHA-256) và `handoff` vào `video-skills-suite/projects/<du-an>/00-intake/script/`.
- **Đồng bộ GitHub:** `juliusbrussee/caveman` → `caveman-compress` *(chỉ dùng nén ghi chú kỹ thuật nội bộ, tuyệt đối không dùng cho kịch bản/thoại/phụ đề)*.

---

## III. Bộ Lệnh Vận hành Hằng ngày

| Tác vụ | Lệnh CLI |
|---|---|
| Cài đặt / Cập nhật GitHub + nối đa nền tảng AI | `install.cmd` / `install.sh` (tự cài phần thiếu), hoặc `node install.mjs` |
| Xem vị trí / gọi lệnh của bộ Edit | `npm run edit` / `npm run edit -- <lệnh> [tham số]` |
| Cài đặt offline (không kiểm tra GitHub) | `npm run setup:offline` |
| Kiểm tra sức khỏe toàn hệ thống | `npm run doctor` |
| Xem danh sách 15 nguồn GitHub | `npm run skills:sources` |
| Cập nhật cả bộ skill (kèm bộ Edit nếu có) | `npm run update` |
| Kiểm tra commit mới trên GitHub (chỉ đọc) | `npm run skills:check` |
| Kéo bản skill mới nhất từ GitHub | `npm run skills:sync` |
| Quét RSS 48h local (Google News + 5 YouTube) | `npm run research:scan` |
| Chạy HCT-ICE CLI | `npm run ice -- new E001 --profile cung-va-cau` |
| Xuất gói script + VO sau G3 | `npm run ice -- export E001` |
| Bộ Edit làm được phong cách này không | `npm run -s edit:styles -- "<mô tả>"` |
| Ghi phong cách edit của tập | `npm run ice -- edit-style E001 --style <mã> --note "..."` |
| Liệt kê bản nháp có thể dọn | `npm run clean` |
| Bàn giao vào dự án Edit | `npm run ice -- handoff E001 --project <du-an>` |
| Gợi ý luật từ góp ý lặp lại | `npm run learn:suggest` |
| Ghi lại luật vào SKILL.md | `npm run learn:sync` |
| Đánh dấu mẫu chuẩn | `npm run ice -- golden E001 --note "..."` |
| Kiểm tra / đăng bản công khai (chủ kho) | `npm run publish:public` / `npm run publish:public -- --push` |
| Chạy toàn bộ bộ kiểm thử Python (unittest) | `npm test` |
