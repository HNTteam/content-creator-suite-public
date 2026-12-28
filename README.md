# Content Creator Suite

Bộ skill tiếng Việt cho AI Agent (Claude Code, Codex, Cursor, Antigravity): từ ý tưởng hoặc video mẫu đến **script + voice over có thẻ cảm xúc**, sẵn sàng bàn giao cho [bộ Edit](https://github.com/HNTteam/video-skills-suite-public).

- 41 skill chia 7 bộ phận; mỗi lần chỉ nạp skill của công đoạn đang làm.
- Ba cổng duyệt: chủ đề (G1) → hướng kể và hook (G2) → script + voice over (G3). AI không tự duyệt thay bạn.
- 12 vibe, kiểm chứng số liệu theo nguồn, kiểm trùng khi viết theo video mẫu, tự học từ góp ý.

## Cài đặt

```powershell
git clone -c core.longpaths=true https://github.com/HNTteam/content-creator-suite-public.git "D:\Editor\Content Creator"
& "D:\Editor\Content Creator\install.cmd" --offline
```

Mở Claude Code trong thư mục đó, rồi dán Mục A của [MASTER_PROMPT_VI.md](./MASTER_PROMPT_VI.md). Cài kèm bộ Edit, macOS/Linux, cập nhật: xem [CAI-DAT-TU-GITHUB.md](./CAI-DAT-TU-GITHUB.md).

## Dùng cho kênh của bạn

Chuẩn biên tập trong kho là bản mẫu, hồ sơ mặc định tên là Cung và Cầu (VB01). Đặt định hướng riêng vào `private/<cùng đường dẫn>`; AI sẽ đọc bản đó thay cho bản mẫu, và git không đưa nó lên GitHub.

## Lệnh hay dùng

| Việc | Lệnh |
|---|---|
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
scripts/       cài đặt, săn tin, đồng bộ skill, đăng bản công khai
private/       định hướng riêng của bạn (không lên GitHub)
ice-workspace/ dữ liệu từng tập (không lên GitHub)
```

Hướng dẫn chi tiết: [SYSTEM_GUIDE_VI.md](./SYSTEM_GUIDE_VI.md).

## Giấy phép

Skill cộng đồng giữ giấy phép riêng của từng tác giả: xem [THIRD_PARTY_NOTICES.md](./THIRD_PARTY_NOTICES.md).
