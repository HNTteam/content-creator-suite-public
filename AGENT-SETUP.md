# Cài hoặc cập nhật bộ Content — các bước cho AI Agent

Người dùng chỉ cần đưa link `https://github.com/HNTteam/content-creator-suite-public`. Đọc hết file này rồi làm lần lượt. Trao đổi bằng tiếng Việt.

**Luật**

- Không tải script về chạy thẳng (`curl … | sh`, `iwr … | iex`). Chỉ `git clone` rồi chạy lệnh có trong thư mục vừa tải.
- Không xóa, không ghi đè dữ liệu của người dùng: `private/`, `ice-workspace/`, `projects/`, thư mục khác tên trùng.
- Máy đã có bộ này thì cập nhật bản đó, không tải bản thứ hai.
- Công cụ hỏi quyền cài phần mềm thì để người dùng tự bấm.

## 1. Tìm bản đã cài

Tìm theo thứ tự, gặp thì dừng: thư mục người dùng chỉ định → khóa `content` trong `~/.editor-suites.json` → `D:\Editor` → `C:\Editor` → `~/Editor` → thư mục đang mở và thư mục cha của nó. Đúng là bộ này khi `package.json` có `"name": "hct-content-creator-suite"`.

- **Đã có:** sang bước 3 trong thư mục đó.
- **Chưa có:** làm bước 2.

## 2. Tải về

Chọn thư mục cha: nơi người dùng chỉ định; không nói gì thì `D:\Editor`, máy không có ổ D thì `C:\Editor`, macOS/Linux thì `~/Editor`. Dấu cách và tiếng Việt đều được, nhưng nên ngắn: trên Windows, đường dẫn tới thư mục `video-skills-suite` nên dưới khoảng 100 ký tự. Nếu trong đó đã có thư mục `Content Creator` chứa thứ khác, hỏi người dùng.

Thiếu Git thì cài trước rồi mở cửa sổ lệnh mới: Windows `winget install --id Git.Git -e`; macOS `xcode-select --install`; Ubuntu/Debian `sudo apt-get install -y git`.

```powershell
git clone -c core.longpaths=true https://github.com/HNTteam/content-creator-suite-public.git "D:\Editor\Content Creator"
```

## 3. Cài hoặc cập nhật (cùng một lệnh)

Windows:

```powershell
& "D:\Editor\Content Creator\setup.cmd" --with-edit
```

macOS/Linux:

```bash
bash "$HOME/Editor/Content Creator/setup.sh" --with-edit
```

- `--with-edit` tải thêm bộ dựng video vào thư mục `video-skills-suite` bên cạnh nếu máy chưa có (nặng hơn nhiều vì có công cụ dựng). Người dùng chỉ cần viết kịch bản thì bỏ cờ này.
- Lệnh chạy lâu: đặt thời gian chờ dài hoặc chạy nền, đừng ngắt giữa chừng. Bị ngắt thì chạy lại đúng lệnh đó.

## 4. Đọc kết quả

Dòng cuối là một trong ba:

| Dòng | Làm gì |
|---|---|
| `KẾT QUẢ: CÀI MỚI OK` | Sang bước 5 |
| `KẾT QUẢ: CẬP NHẬT OK` | Báo phiên bản mới, sang bước 5 |
| `KẾT QUẢ: CẦN XỬ LÝ: …` | Đọc dòng `DỪNG`, `FAIL`, `MISS` phía trên, làm theo các bước in sẵn. Không tự `git reset`, không xóa thư mục |

Nói lại cho người dùng mọi dòng `FAIL`, `MISS` và `Cảnh báo`, kể cả khi kết quả là OK.

## 5. Bàn giao cho người dùng

1. Nói bộ nằm ở đâu, bản nào (file `VERSION`), có bộ dựng video chưa.
2. Nhắc mở **phiên mới** ngay trong thư mục `Content Creator`, rồi dán Mục A của `MASTER_PROMPT_VI.md`.
3. Tập mới luôn nằm ở `ice-workspace/projects/<ID>`; dự án dựng nằm ở `projects/<tên>` của bộ dựng video. Máy mới không có tập cũ; muốn làm tiếp thì xem "Chuyển dự án sang máy mới" trong `CAI-DAT-TU-GITHUB.md`.
