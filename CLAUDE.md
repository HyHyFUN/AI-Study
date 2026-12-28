# Task API

REST API quản lý task, dùng để thực hành Claude Code. Dữ liệu lưu trong bộ nhớ, không có database.

## Môi trường
- Java 8: không dùng `var`, `record`, `List.of`, text block, `Stream.toList()`
- Spring Boot 2.7: dùng `javax.validation`, không dùng `jakarta.validation`

## Lệnh
- Chạy toàn bộ test: `mvn -q test`
- Chạy một class test: `mvn -q test -Dtest=TaskServiceTest`
- Chạy ứng dụng: `mvn spring-boot:run` (port 8080)

## Kiến trúc
Controller → Service → Repository, mỗi tầng chỉ gọi tầng ngay dưới nó.
- `Task` là immutable: muốn đổi trạng thái thì tạo object mới, không thêm setter

## Quy trình
- `docs/api-spec.md` là nguồn chuẩn về hành vi API. Đọc trước khi thêm hoặc sửa endpoint, và cập nhật cột Trạng thái khi làm xong
- Chỉ báo hoàn thành sau khi `mvn -q test` đã pass
- Trả lời bằng tiếng Việt; code và tên biến bằng tiếng Anh
- Mở đầu mọi câu trả lời bằng một dòng "Tóm tắt: ..."