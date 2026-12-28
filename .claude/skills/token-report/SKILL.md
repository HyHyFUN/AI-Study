---
name: token-report
description: Tổng hợp lượng token và chi phí Claude Code đã dùng trong dự án này theo task, ngày và model, rồi xuất file report. Dùng khi người dùng muốn xem, theo dõi hoặc xuất báo cáo token hay chi phí đã sử dụng.
argument-hint: "[mã task, ví dụ T-01]"
allowed-tools: Bash(python scripts/token_report.py), PowerShell(python scripts/token_report.py), Read
---
Task cần xem: $ARGUMENTS (để trống thì xem tất cả)

1. Từ thư mục gốc dự án, chạy đúng lệnh `python scripts/token_report.py`.
2. Nếu lệnh lỗi:
   - File đang mở trong Excel: nhờ người dùng đóng file rồi chạy lại. Không tự tắt chương trình của họ.
   - Lỗi khác: tìm nguyên nhân, sửa và chạy lại đến khi xuất được report. Nếu phải sửa script thì nói rõ đã sửa gì.
   - Không xóa `reports/token-by-session.csv`: file này giữ số liệu của những phiên đã bị dọn log.
3. Đọc `reports/token-report.md`. Mọi con số trong câu trả lời lấy từ file này, không tự cộng hay ước lượng.
4. Trả lời ngắn gọn:
   - Tổng chi phí và tổng output
   - Ba task tốn nhất, hoặc riêng task được yêu cầu. Không tìm thấy mã task thì nói rõ và nhắc cách gắn mã: `/rename T-01 Tên task`
   - Phiên nào chưa có chi phí, nếu có
   - Link tới `reports/token-report.md` và hai file CSV trong `reports/`
