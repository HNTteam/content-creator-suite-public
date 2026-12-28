# Content Creator Suite

> **Dành cho AI Agent (đọc phần này trước):** người dùng đưa link kho này nghĩa là muốn cài hoặc cập nhật nó trên máy họ. Mở [AGENT-SETUP.md](./AGENT-SETUP.md) và làm theo từng bước.

**Cài bằng một câu:** chép câu này đưa cho AI Agent của bạn (Claude Code, Codex, Cursor, Antigravity):

```text
Cài (hoặc cập nhật) bộ skill này giúp mình: https://github.com/HNTteam/content-creator-suite-public
```

Bộ skill tiếng Việt cho AI Agent (Claude Code, Codex, Cursor, Antigravity): từ ý tưởng hoặc video mẫu đến **script + voice over có thẻ cảm xúc**, sẵn sàng bàn giao cho [bộ Edit](https://github.com/HNTteam/video-skills-suite-public).

- 41 skill chia 7 bộ phận; mỗi lần chỉ nạp skill của công đoạn đang làm.
- Ba cổng duyệt: chủ đề (G1) → hướng kể và hook (G2) → script + voice over (G3). AI không tự duyệt thay bạn.
- 12 vibe, kiểm chứng số liệu theo nguồn, kiểm trùng khi viết theo video mẫu, tự học từ góp ý.

## Cài đặt bằng tay

```powershell
git clone -c core.longpaths=true https://github.com/HNTteam/content-creator-suite-public.git "D:\Editor\Content Creator"
& "D:\Editor\Content Creator\setup.cmd" --with-edit
```

`--with-edit` cài kèm [bộ dựng video](https://github.com/HNTteam/video-skills-suite-public); chỉ viết kịch bản thì bỏ đi. Chạy lại `setup.cmd` lúc nào cũng được: đã cài rồi thì nó cập nhật. Mở Claude Code trong thư mục đó, rồi dán Mục A của [MASTER_PROMPT_VI.md](./MASTER_PROMPT_VI.md). macOS/Linux, chuyển máy, xử lý lỗi: [CAI-DAT-TU-GITHUB.md](./CAI-DAT-TU-GITHUB.md).

## Dùng cho kênh của bạn

Chuẩn biên tập trong kho là bản mẫu, hồ sơ mặc định tên là Cung và Cầu (VB01). Đặt định hướng riêng vào `private/<cùng đường dẫn>`; AI sẽ đọc bản đó thay cho bản mẫu, và git không đưa nó lên GitHub.

## Lệnh hay dùng

| Việc | Lệnh |
|---|---|
| Cập nhật cả bộ skill | `npm run update` |
| Kiểm tra máy | `npm run doctor` |
| Săn tin 48 giờ | `npm run research:scan` |
| Tạo tập mới | `npm run ice -- new E001 --profile cung-va-cau` |
| Đóng gói sau khi duyệt G3 | `npm run ice -- export E001` |
| Bàn giao sang bộ Edit | `npm run ice -- handoff E001 --project <du-an>` |
| Góp ý lặp lại chưa thành luật | `npm run learn:suggest` |
| Xem và cập nhật skill cộng đồng | `npm run skills:check` · `npm run skills:sync` |
| Chạy test | `npm test` |

## Cấu trúc

```text
00-orchestrator/ … 06-handoff-and-efficiency/   41 skill theo 7 bộ phận
engine/        CLI ice.py, mẫu JSON, danh sách thẻ cảm xúc
scripts/       cài đặt, cập nhật, săn tin, đồng bộ skill
examples/      tập mẫu hoàn chỉnh để xem một tập đạt chuẩn
private/       định hướng riêng của bạn (không lên GitHub)
ice-workspace/ dữ liệu từng tập (không lên GitHub)
```

Hướng dẫn chi tiết: [SYSTEM_GUIDE_VI.md](./SYSTEM_GUIDE_VI.md).

## Skill cộng đồng và link nguồn

| Nguồn GitHub | Skill | Bộ phận | Giấy phép |
|---|---|---|---|
| [coreyhaines31/marketingskills](https://github.com/coreyhaines31/marketingskills) | `mkt-content-strategy`, `mkt-copywriting`, `mkt-copy-editing`, `mkt-social` | 01 | MIT |
| [charlie947/social-media-skills](https://github.com/charlie947/social-media-skills) | `social-niche-research`, `social-content-matrix`, `social-analytics-dashboard`, `social-hook-generator`, `social-voice-builder`, `social-reels-scripting`, `social-post-writer`, `social-post-scorer` | 01, 02 | MIT |
| [jwynia/agent-skills](https://github.com/jwynia/agent-skills) | `story-dialogue`, `story-joke-engineering`, `story-voice-analysis` | 02 | MIT |
| [blader/humanizer](https://github.com/blader/humanizer) | `humanizer` | 03 | MIT |
| [finolabs/vietnamizer](https://github.com/finolabs/vietnamizer) | `vietnamizer` | 03 | MIT |
| [vophuthinh/natural-writing](https://github.com/vophuthinh/natural-writing) | `natural-writing` | 03 | MIT |
| [monasprox/humanizer](https://github.com/monasprox/humanizer) | `monasprox-humanizer` | 03 | MIT |
| [cuongducle/viet-humanize](https://github.com/cuongducle/viet-humanize) | `viet-humanize` | 03 | MIT |
| [longhang2004/vietnamese-humanizer](https://github.com/longhang2004/vietnamese-humanizer) | `vi-*` | 03 | MIT |
| [thanhan-a17/vietnamese-writer-skill](https://github.com/thanhan-a17/vietnamese-writer-skill) | `vietnamese-writer-skill` | 03 | MIT |
| [Seastorm136/vietnamese-human-writing-skill](https://github.com/Seastorm136/vietnamese-human-writing-skill) | `vietnamese-human-writing` | 03 | MIT |
| [ThomasPraun/spoken-script](https://github.com/ThomasPraun/spoken-script) | `spoken-script` | 04 | MIT |
| [SterlingChin/video-production-skills](https://github.com/SterlingChin/video-production-skills) | `video-production`, `video-scriptwriter` | 04 | MIT |
| [juliusbrussee/caveman](https://github.com/juliusbrussee/caveman) | `caveman-compress` | 06 | Apache-2.0 |

Các skill này tự cập nhật lên bản mới nhất từ link trên khi cài và khi chạy `npm run ice` (tối đa mỗi giờ kiểm tra một lần, mất mạng thì dùng bản đang có). Mỗi lần đổi, lệnh in nguồn, commit cũ và mới, đồng thời ghi vào `.sync-log.txt`. Đây là nội dung của bên thứ ba, chưa được chúng tôi rà lại từng bản. Tắt tự cập nhật: `node install.mjs --no-auto-sync`.

## Giấy phép

Skill cộng đồng giữ giấy phép riêng của từng tác giả: xem [THIRD_PARTY_NOTICES.md](./THIRD_PARTY_NOTICES.md).
