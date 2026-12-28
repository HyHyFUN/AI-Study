---
name: check-spec
description: Đối chiếu docs/api-spec.md với code và test của Task API rồi báo cáo chỗ lệch, chỉ đọc, không sửa file. Dùng khi người dùng muốn kiểm tra code hoặc test có khớp đặc tả không, hoặc cột Trạng thái có đúng không.
argument-hint: "[METHOD] [path]"
disallowed-tools: Edit, Write, NotebookEdit, Bash, PowerShell, Agent
---
Phạm vi: $ARGUMENTS (để trống thì kiểm tra mọi endpoint)

Chỉ đọc và báo cáo. Không sửa code, test hay đặc tả, kể cả khi thấy lỗi rõ ràng. Không chạy test: kết luận dựa trên việc đọc code.

1. Đọc `docs/api-spec.md`. Tách mô tả của từng endpoint thành từng yêu cầu riêng: status thành công, trường hợp lỗi, ràng buộc đầu vào, hành vi khi gọi lại. Nếu endpoint trong phạm vi không có trong đặc tả, vẫn đối chiếu phần code và báo là thiếu đặc tả.
2. Đọc toàn bộ `src/main/java` và `src/test/java`. Theo từng yêu cầu từ Controller qua Service đến Repository, gồm cả DTO và exception. Không kết luận chỉ từ tên method hay tên test.
3. Với mỗi yêu cầu, xác định:
   - Code: đúng, sai hoặc chưa có
   - Test: có assert đúng yêu cầu đó không, ở tầng nào. Test Controller mock Service nên chỉ chứng minh phần HTTP, không chứng minh logic của Service
4. Đối chiếu chiều ngược lại: endpoint hoặc hành vi client nhìn thấy được có trong code nhưng đặc tả không nhắc tới.
5. Đối chiếu cột Trạng thái: ghi "Xong" mà code thiếu hoặc sai, hoặc code đã đủ mà chưa ghi "Xong".

## Báo cáo

Bảng tổng quan, mỗi endpoint một dòng:

| Endpoint | Trạng thái trong đặc tả | Code | Test |
|---|---|---|---|

Sau đó liệt kê các chỗ lệch theo thứ tự:
1. Code sai hoặc thiếu so với đặc tả
2. Cột Trạng thái không đúng
3. Yêu cầu chưa có test
4. Code có nhưng đặc tả không nhắc tới

Mỗi chỗ lệch ghi: yêu cầu trong đặc tả, `file:line`, khác nhau thế nào, đề xuất sửa code, test hay đặc tả. Bỏ qua nhóm không có gì. Đặc tả là nguồn chuẩn; nếu đặc tả mơ hồ thì nêu câu hỏi thay vì tự kết luận là lỗi.

Nếu mọi thứ khớp, nói rõ là khớp. Cuối báo cáo ghi rõ là chưa chạy test.
