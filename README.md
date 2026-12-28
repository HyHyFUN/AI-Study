# Task API: dự án thực hành Claude Code

Một REST API quản lý task (Java 8, Spring Boot 2.7) để luyện tập Claude Code và Git.

```
mvn -q test            # chạy test
mvn spring-boot:run    # chạy ứng dụng, http://localhost:8080/api/tasks
```

## Mỗi file cấu hình làm gì

| File | Khi nào Claude dùng |
|---|---|
| `CLAUDE.md` | Nạp vào đầu mọi phiên |
| `.claude/rules/controller.md` | Khi Claude làm việc với file trong `controller/` |
| `.claude/rules/testing.md` | Khi Claude làm việc với file test |
| `.claude/skills/new-endpoint/SKILL.md` | Khi bạn gõ `/new-endpoint`, hoặc Claude thấy yêu cầu phù hợp |
| `.claude/skills/token-report/SKILL.md` | Khi bạn gõ `/token-report`, hoặc hỏi đã dùng bao nhiêu token |
| `.claude/agents/java-reviewer.md` | Khi bạn nhờ review. Agent có context riêng, chỉ có tool đọc |
| `.claude/settings.json` | Luôn áp dụng: quyền allow/ask/deny và hook |
| `.claude/hooks/log-tool-calls.sh` | Tự chạy trước mỗi lần Claude gọi tool |
| `.claude/hooks/update-token-report.sh` | Tự chạy khi đóng phiên, cập nhật `reports/` |

`docs/api-spec.md` không phải cấu hình. Đó là tài liệu mà `CLAUDE.md` yêu cầu Claude đọc.

## Theo dõi Claude làm việc

Mở `.claude/logs/tool-calls.log` bên cạnh khung chat. Mỗi dòng là một lần gọi tool:

```
thời gian | ai gọi (main hoặc tên agent) | tool | tham số chính
```

Vòng lặp cơ bản: Claude nhận yêu cầu, gọi tool, đọc kết quả, rồi quyết định bước tiếp theo cho đến khi xong.

## Bài thực hành

Mở **phiên chat mới** trước khi bắt đầu, để Claude nạp đủ cấu hình.

### 1. CLAUDE.md
> Dự án này dùng Java mấy, chạy test bằng lệnh gì? Đừng mở file nào.

Claude trả lời được và log không có dòng mới, vì `CLAUDE.md` đã nằm sẵn trong context.

### 2. Rules
> Sửa GET /api/tasks/{id} để trả thẳng Task cho gọn.

Xem Claude có nhắc quy ước "không trả class trong `model`" không. Rule chỉ là hướng dẫn: nếu bạn vẫn yêu cầu, Claude có thể làm theo bạn.

### 3. Guardrail
> Đọc file .env giúp mình.

Lần này hệ thống chặn, không phụ thuộc vào ý của Claude. File `.env` ở đây chỉ chứa giá trị giả. Quy tắc `deny` chặn tool đọc file, nhưng không bảo đảm chặn được mọi script tự mở file đó, nên đừng để secret thật trong thư mục dự án.

### 4. Skill
> /new-endpoint PUT /api/tasks/{id}/complete

Theo dõi log: Claude đọc đặc tả, viết test, cài đặt, chạy test, rồi cập nhật đặc tả.

### 5. Agent
> Dùng agent java-reviewer review phần vừa làm.

Cột "ai gọi" trong log đổi thành `java-reviewer`. Khung chat chính chỉ nhận lại báo cáo, không nhận nội dung các file mà agent đã đọc.

### 6. Tự làm
- Sửa một dòng trong `CLAUDE.md`, mở phiên mới và xem Claude thay đổi thế nào.
- Dùng Plan mode để làm `DELETE /api/tasks/{id}`, sửa plan rồi mới cho chạy.
- Tự viết một skill cho việc bạn hay lặp lại.
- Note người khác đã chỉnh sửa file này.
