---
name: ice-editorial-memory
description: Vòng tự học và tự nâng cấp của bộ Content (V1.1). Ghi nguyên văn góp ý, truy xuất learn-context theo vibe/stage/format, gợi ý bài học lặp lại (learn-suggest), xác nhận luật (lesson) và tự ghi luật vào SKILL.md (lessons-sync), đánh dấu mẫu chuẩn (golden), đọc bài học về lời/giọng từ phòng Edit.
---

# Bộ Nhớ, Tự Học & Tự Nâng Cấp (`ice-editorial-memory`)

## Vòng tự học (chạy mỗi tập)
1. **Đọc trước khi làm** (trước G1, G2, G3 và khi resume):
   ```powershell
   npm run ice -- learn-context --stage <topic|direction|script> --vibe <VBxx> [--format Fxx]
   ```
   Kết quả gồm: 8 góp ý gần nhất, luật đã xác nhận, 3 mẫu đã duyệt (mẫu **golden** lên đầu), `vibe_stats` (nhịp âm tiết/giây, độ dài câu, thời lượng trung bình của các bản đã duyệt cùng vibe) và `edit_room_lessons` (bài học về hook/lời/giọng đọc mà phòng Edit đã ghi trong `<bộ Edit>/studio-library/learned/lessons.json`). Áp dụng luật; dùng góp ý cũ như giả thuyết.
2. **Ghi góp ý ngay, nguyên văn, trước khi sửa** (không cần xin phép):
   ```powershell
   npm run ice -- feedback <ID> --stage <topic|direction|script|all> --note "<nguyên văn>" [--format Fxx]
   ```
   Không ghi lời AI tự suy diễn như lời người dùng. Ghi xong mới `reopen`.
3. **Sau khi G3 duyệt:** hỏi bằng nút "Lưu bản này làm mẫu chuẩn cho vibe?" Nếu đồng ý: `npm run ice -- golden <ID> --note "<lý do>"`.
4. **Gợi ý luật mới:** sau mỗi tập (hoặc khi người dùng nói "nhớ nhé"), chạy `npm run ice -- learn-suggest --vibe <VBxx>`. Lệnh gom các góp ý lặp ≥ 2 lần chưa thành luật. Trình từng ứng viên bằng nút (Lưu thành luật / Chỉ áp dụng tập này / Bỏ qua), câu chữ luật do bạn đề xuất ngắn gọn, cụ thể.
5. **Xác nhận luật** (chỉ khi người dùng đồng ý):
   ```powershell
   npm run ice -- lesson <ID> <KEY> confirm --scope <stage|all> --note "<luật>" --evidence <ID:INDEX> ... [--format Fxx]
   npm run ice -- lesson <ID> <KEY> revoke --scope <stage|all> --note "<lý do>"
   ```
   Lệnh tự chạy `lessons-sync`: ghi `ice-workspace/LESSONS.md` và khối **"Bài học bắt buộc"** (giữa `<!-- lessons:start -->` và `<!-- lessons:end -->`) vào SKILL.md phụ trách: topic → `ice-trend-radar`; direction → `ice-creative-direction`; script → `ice-human-writing` + `ice-production-script`; all → `content-pipeline-router`. Luật đi kèm bộ skill mà máy này chưa biết được giữ nguyên; muốn bỏ thì `revoke` đúng `KEY` ghi ở cuối luật. Chạy tay: `npm run ice -- lessons-sync`.

## Tự nâng cấp
- Mỗi 5 tập đã bàn giao: chạy `learn-suggest`, xem `vibe_stats` để chỉnh mốc nhịp trong `vibes.md` nếu người dùng đồng ý, và chạy `npm run skills:check` để xem skill cộng đồng có bản mới.
- Khi phòng Edit có bài học về lời/giọng lặp ≥ 2 lần (`mandatory: true` trong `edit_room_lessons`), đề xuất biến thành luật `script` của bộ Content.
- Không tự đổi Content DNA, dữ kiện hay bản đã duyệt; không tự huấn luyện model.

## Tài liệu tham chiếu
- `references/memory.md`: cơ chế lưu lịch sử, phân biệt sửa riêng tập và luật dài hạn, golden samples, analytics 24h/7d.
