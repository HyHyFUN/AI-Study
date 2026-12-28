---
name: new-endpoint
description: Thêm một endpoint mới vào Task API theo đúng đặc tả, gồm Controller, Service, Repository và test. Dùng khi người dùng muốn thêm hoặc cài đặt một endpoint.
argument-hint: "[METHOD] [path]"
---
Thêm endpoint: $ARGUMENTS

1. Đọc `docs/api-spec.md`. Nếu endpoint không có trong đó, dừng lại và hỏi người dùng hành vi mong muốn.
2. Đọc `TaskController`, `TaskService` và `TaskRepository` để theo đúng cách viết hiện có.
3. Viết test cho Service và Controller trước, gồm cả trường hợp lỗi.
4. Cài đặt theo thứ tự Repository, Service, Controller. Chỉ thêm phần endpoint này cần.
5. Chạy `mvn -q test` và sửa đến khi pass.
6. Đổi trạng thái của endpoint trong `docs/api-spec.md` thành "Xong".
7. Tóm tắt các file đã đổi và kết quả test.
