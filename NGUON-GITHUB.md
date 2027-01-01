# Nguồn GitHub và cập nhật an toàn của bộ Content

Bản công khai của bộ Content nằm tại [HNTteam/content-creator-suite-public](https://github.com/HNTteam/content-creator-suite-public). Danh sách được đối chiếu ngày 30/12/2026. Máy chủ kho riêng không tự kéo đè từ kho công khai.

## Cách sử dụng

Khi cài và khi chạy `npm run ice`, bộ công cụ kiểm tra nhánh `main`. Các lần tự kiểm tra cách nhau ít nhất 60 phút. Khi không có công việc, máy không chạy nền.

| Lệnh | Tác dụng |
|---|---|
| `npm run skills:sources` | Liệt kê nguồn |
| `npm run skills:check` | Chỉ xem trạng thái trên GitHub |
| `npm run skills:sync -- --dry-run` | Tải tạm và kiểm tra thay đổi, không áp dụng |
| `npm run skills:sync` | Rà lại và áp dụng tài liệu đủ điều kiện |
| `node install.mjs --no-auto-sync` | Tắt đồng bộ tự động |
| `node install.mjs --auto-sync` | Bật lại |

Dùng `--offline` cho lần chạy không kiểm tra GitHub. Đồng bộ tự động chỉ nhận thay đổi trong tệp Markdown hoặc văn bản đã có, cùng lịch sử Git và khớp bản gốc trên máy. Không tự thêm, xóa hoặc chạy mã từ skill mới. Tệp phải qua bộ lọc nội dung và trình quét mã độc. Windows dùng Microsoft Defender. Hệ khác cần ClamAV. Nếu trình quét lỗi, bị bỏ qua hoặc phát hiện nguy cơ, bộ công cụ giữ nguyên bản cũ. Việc quét không bảo đảm phát hiện mọi mã độc hoặc chỉ dẫn gây hại.

`HOLD` nghĩa là cần xem lại bản thay đổi. `PIN` giữ nguyên phiên bản đã ghim. `SAME` nghĩa là kho có thay đổi nhưng phần skill dùng trên máy vẫn như cũ. Xem `.sync-log.txt`, `.sync-state.json` và thư mục `_cap-nhat-sao-luu/`. Cơ chế này áp dụng cho nguồn skill đã đăng ký. Mã của chính bộ cài, gói npm, pip và công cụ phụ trợ có quy trình riêng.

## Các nhóm nhận từ GitHub

| Nhóm | Kho gốc | Phiên bản trên máy | Kết quả kiểm tra |
|---|---|---|---|
| marketingskills | [coreyhaines31/marketingskills](https://github.com/coreyhaines31/marketingskills) | [52e78c716a](https://github.com/coreyhaines31/marketingskills/tree/52e78c716af775e50b80f72025413872aa0b09b5) | Không đổi tệp liên quan |
| social-media-research | [charlie947/social-media-skills](https://github.com/charlie947/social-media-skills) | [78e9a012ac](https://github.com/charlie947/social-media-skills/tree/78e9a012ac8bd2ad3efefce7c5511f4fca572d5b) | Không đổi tệp liên quan |
| social-media-creative | [charlie947/social-media-skills](https://github.com/charlie947/social-media-skills) | [069809d9f4](https://github.com/charlie947/social-media-skills/tree/069809d9f43c5062218085a76e01a68ca1803536) | Đã cập nhật |
| jwynia-story-craft | [jwynia/agent-skills](https://github.com/jwynia/agent-skills) | [e02ec7e226](https://github.com/jwynia/agent-skills/tree/e02ec7e226a6e4f8419fd3b88a1d8e472d421b32) | Đã khớp |
| blader-humanizer | [blader/humanizer](https://github.com/blader/humanizer) | [772ddef05e](https://github.com/blader/humanizer/tree/772ddef05eaca885ea74a24eb3ff56c96a200a3b) | Không đổi tệp liên quan |
| finolabs-vietnamizer | [finolabs/vietnamizer](https://github.com/finolabs/vietnamizer) | [d8e5471ca8](https://github.com/finolabs/vietnamizer/tree/d8e5471ca8bf5e75604a09b58659bc0697f5c7bf) | Đã khớp |
| vophuthinh-natural-writing | [vophuthinh/natural-writing](https://github.com/vophuthinh/natural-writing) | [f95663c8f1](https://github.com/vophuthinh/natural-writing/tree/f95663c8f1f79ceee7ce83b2e9db36f6d50c3134) | Đã khớp |
| monasprox-humanizer | [monasprox/humanizer](https://github.com/monasprox/humanizer) | [b969c4290e](https://github.com/monasprox/humanizer/tree/b969c4290e4e4841c16fda258338ef91511aaac9) | Đã khớp |
| cuongducle-viet-humanize | [cuongducle/viet-humanize](https://github.com/cuongducle/viet-humanize) | [f87e89984c](https://github.com/cuongducle/viet-humanize/tree/f87e89984c6a70e4a884d8ed4182938b64958232) | Đã khớp |
| longhang2004-vietnamese-humanizer | [longhang2004/vietnamese-humanizer](https://github.com/longhang2004/vietnamese-humanizer) | [1e01e7153f](https://github.com/longhang2004/vietnamese-humanizer/tree/1e01e7153fee364a90d7530def259923908bb6a7) | Đã khớp |
| thanhan-vietnamese-writer | [thanhan-a17/vietnamese-writer-skill](https://github.com/thanhan-a17/vietnamese-writer-skill) | [67ca09840a](https://github.com/thanhan-a17/vietnamese-writer-skill/tree/67ca09840aed2d2213c24c123cc680e26e24e3bd) | Đã khớp |
| seastorm-vietnamese-human-writing | [Seastorm136/vietnamese-human-writing-skill](https://github.com/Seastorm136/vietnamese-human-writing-skill) | [fcb14ee9af](https://github.com/Seastorm136/vietnamese-human-writing-skill/tree/fcb14ee9af9bf72e0a933cfb2794b8aca277d8b8) | Đã khớp |
| spoken-script | [ThomasPraun/spoken-script](https://github.com/ThomasPraun/spoken-script) | [45f5326b74](https://github.com/ThomasPraun/spoken-script/tree/45f5326b7403fc1865fd4da8ee6ed0c3e383f66b) | Đã khớp |
| video-production-skills | [SterlingChin/video-production-skills](https://github.com/SterlingChin/video-production-skills) | [7c06790e9b](https://github.com/SterlingChin/video-production-skills/tree/7c06790e9bc1d83662b749b2fa09e62fe8c2b1ef) | Đã khớp |
| caveman-internal | [juliusbrussee/caveman](https://github.com/juliusbrussee/caveman) | [95227c7c98](https://github.com/juliusbrussee/caveman/tree/95227c7c981aa64e97c2398cb3d704e2612fe4b7) | Đã khớp |

## Danh mục 42 skill

Mục thuộc bộ chính không có nguồn cập nhật riêng trong danh sách tự động.

| Skill | Thư mục | Nguồn |
|---|---|---|
| [content-pipeline-router](./00-orchestrator/content-pipeline-router/SKILL.md) | 00-orchestrator | Bộ chính |
| [ice-guided-workflow](./00-orchestrator/ice-guided-workflow/SKILL.md) | 00-orchestrator | Bộ chính |
| [ice-auto-research-radar](./01-research-and-strategy/ice-auto-research-radar/SKILL.md) | 01-research-and-strategy | Bộ chính |
| [ice-deep-research](./01-research-and-strategy/ice-deep-research/SKILL.md) | 01-research-and-strategy | Bộ chính |
| [ice-trend-radar](./01-research-and-strategy/ice-trend-radar/SKILL.md) | 01-research-and-strategy | Bộ chính |
| [mkt-content-strategy](./01-research-and-strategy/mkt-content-strategy/SKILL.md) | 01-research-and-strategy | [coreyhaines31/marketingskills](https://github.com/coreyhaines31/marketingskills) |
| [mkt-copy-editing](./01-research-and-strategy/mkt-copy-editing/SKILL.md) | 01-research-and-strategy | [coreyhaines31/marketingskills](https://github.com/coreyhaines31/marketingskills) |
| [mkt-copywriting](./01-research-and-strategy/mkt-copywriting/SKILL.md) | 01-research-and-strategy | [coreyhaines31/marketingskills](https://github.com/coreyhaines31/marketingskills) |
| [mkt-social](./01-research-and-strategy/mkt-social/SKILL.md) | 01-research-and-strategy | [coreyhaines31/marketingskills](https://github.com/coreyhaines31/marketingskills) |
| [social-analytics-dashboard](./01-research-and-strategy/social-analytics-dashboard/SKILL.md) | 01-research-and-strategy | [charlie947/social-media-skills](https://github.com/charlie947/social-media-skills) |
| [social-content-matrix](./01-research-and-strategy/social-content-matrix/SKILL.md) | 01-research-and-strategy | [charlie947/social-media-skills](https://github.com/charlie947/social-media-skills) |
| [social-niche-research](./01-research-and-strategy/social-niche-research/SKILL.md) | 01-research-and-strategy | [charlie947/social-media-skills](https://github.com/charlie947/social-media-skills) |
| [topic-keywords](./01-research-and-strategy/topic-keywords/SKILL.md) | 01-research-and-strategy | Bộ chính |
| [ice-creative-direction](./02-hooks-and-creative/ice-creative-direction/SKILL.md) | 02-hooks-and-creative | Bộ chính |
| [social-hook-generator](./02-hooks-and-creative/social-hook-generator/SKILL.md) | 02-hooks-and-creative | [charlie947/social-media-skills](https://github.com/charlie947/social-media-skills) |
| [social-post-scorer](./02-hooks-and-creative/social-post-scorer/SKILL.md) | 02-hooks-and-creative | [charlie947/social-media-skills](https://github.com/charlie947/social-media-skills) |
| [social-post-writer](./02-hooks-and-creative/social-post-writer/SKILL.md) | 02-hooks-and-creative | [charlie947/social-media-skills](https://github.com/charlie947/social-media-skills) |
| [social-reels-scripting](./02-hooks-and-creative/social-reels-scripting/SKILL.md) | 02-hooks-and-creative | [charlie947/social-media-skills](https://github.com/charlie947/social-media-skills) |
| [social-voice-builder](./02-hooks-and-creative/social-voice-builder/SKILL.md) | 02-hooks-and-creative | [charlie947/social-media-skills](https://github.com/charlie947/social-media-skills) |
| [story-dialogue](./02-hooks-and-creative/story-dialogue/SKILL.md) | 02-hooks-and-creative | [jwynia/agent-skills](https://github.com/jwynia/agent-skills) |
| [story-joke-engineering](./02-hooks-and-creative/story-joke-engineering/SKILL.md) | 02-hooks-and-creative | [jwynia/agent-skills](https://github.com/jwynia/agent-skills) |
| [story-voice-analysis](./02-hooks-and-creative/story-voice-analysis/SKILL.md) | 02-hooks-and-creative | [jwynia/agent-skills](https://github.com/jwynia/agent-skills) |
| [humanizer](./03-vietnamese-writing-humanize/humanizer/SKILL.md) | 03-vietnamese-writing-humanize | [blader/humanizer](https://github.com/blader/humanizer) |
| [ice-human-writing](./03-vietnamese-writing-humanize/ice-human-writing/SKILL.md) | 03-vietnamese-writing-humanize | Bộ chính |
| [monasprox-humanizer](./03-vietnamese-writing-humanize/monasprox-humanizer/SKILL.md) | 03-vietnamese-writing-humanize | [monasprox/humanizer](https://github.com/monasprox/humanizer) |
| [natural-writing](./03-vietnamese-writing-humanize/natural-writing/SKILL.md) | 03-vietnamese-writing-humanize | [vophuthinh/natural-writing](https://github.com/vophuthinh/natural-writing) |
| [vi-grammar-checker-vi](./03-vietnamese-writing-humanize/vi-grammar-checker-vi/SKILL.md) | 03-vietnamese-writing-humanize | [longhang2004/vietnamese-humanizer](https://github.com/longhang2004/vietnamese-humanizer) |
| [vi-humanizer-vi](./03-vietnamese-writing-humanize/vi-humanizer-vi/SKILL.md) | 03-vietnamese-writing-humanize | [longhang2004/vietnamese-humanizer](https://github.com/longhang2004/vietnamese-humanizer) |
| [vi-style-guide-vi](./03-vietnamese-writing-humanize/vi-style-guide-vi/SKILL.md) | 03-vietnamese-writing-humanize | [longhang2004/vietnamese-humanizer](https://github.com/longhang2004/vietnamese-humanizer) |
| [vi-translationese-cleaner-vi](./03-vietnamese-writing-humanize/vi-translationese-cleaner-vi/SKILL.md) | 03-vietnamese-writing-humanize | [longhang2004/vietnamese-humanizer](https://github.com/longhang2004/vietnamese-humanizer) |
| [viet-humanize](./03-vietnamese-writing-humanize/viet-humanize/SKILL.md) | 03-vietnamese-writing-humanize | [cuongducle/viet-humanize](https://github.com/cuongducle/viet-humanize) |
| [vietnamese-human-writing](./03-vietnamese-writing-humanize/vietnamese-human-writing/SKILL.md) | 03-vietnamese-writing-humanize | [Seastorm136/vietnamese-human-writing-skill](https://github.com/Seastorm136/vietnamese-human-writing-skill) |
| [vietnamese-writer-skill](./03-vietnamese-writing-humanize/vietnamese-writer-skill/SKILL.md) | 03-vietnamese-writing-humanize | [thanhan-a17/vietnamese-writer-skill](https://github.com/thanhan-a17/vietnamese-writer-skill) |
| [vietnamizer](./03-vietnamese-writing-humanize/vietnamizer/SKILL.md) | 03-vietnamese-writing-humanize | [finolabs/vietnamizer](https://github.com/finolabs/vietnamizer) |
| [ice-production-script](./04-spoken-and-production-script/ice-production-script/SKILL.md) | 04-spoken-and-production-script | Bộ chính |
| [spoken-script](./04-spoken-and-production-script/spoken-script/SKILL.md) | 04-spoken-and-production-script | [ThomasPraun/spoken-script](https://github.com/ThomasPraun/spoken-script) |
| [video-production](./04-spoken-and-production-script/video-production/SKILL.md) | 04-spoken-and-production-script | [SterlingChin/video-production-skills](https://github.com/SterlingChin/video-production-skills) |
| [video-scriptwriter](./04-spoken-and-production-script/video-scriptwriter/SKILL.md) | 04-spoken-and-production-script | [SterlingChin/video-production-skills](https://github.com/SterlingChin/video-production-skills) |
| [ice-editorial-memory](./05-qa-and-editorial-memory/ice-editorial-memory/SKILL.md) | 05-qa-and-editorial-memory | Bộ chính |
| [ice-editorial-qa](./05-qa-and-editorial-memory/ice-editorial-qa/SKILL.md) | 05-qa-and-editorial-memory | Bộ chính |
| [caveman-compress](./06-handoff-and-efficiency/caveman-compress/SKILL.md) | 06-handoff-and-efficiency | [juliusbrussee/caveman](https://github.com/juliusbrussee/caveman) |
| [ice-production-handoff](./06-handoff-and-efficiency/ice-production-handoff/SKILL.md) | 06-handoff-and-efficiency | Bộ chính |

## Thư viện và tài liệu tham khảo

Các nguồn này không tự thay mã khi đồng bộ tài liệu skill.

- open-seo · [every-app/open-seo](https://github.com/every-app/open-seo) (ý tưởng cho `topic-keywords`)
- ai-research-skills · [orchestra-research/AI-research-SKILLs](https://github.com/orchestra-research/AI-research-SKILLs)

Tham khảo [Microsoft Defender](https://learn.microsoft.com/en-us/defender-endpoint/command-line-arguments-microsoft-defender-antivirus) và [npm ci](https://docs.npmjs.com/cli/v11/commands/npm-ci/).
