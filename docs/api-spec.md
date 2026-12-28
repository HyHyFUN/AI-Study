# Đặc tả Task API

| Method | Path | Mô tả | Trạng thái |
|---|---|---|---|
| GET | `/api/tasks` | Lấy danh sách task | Xong |
| GET | `/api/tasks/{id}` | Lấy một task, không có thì trả 404 | Xong |
| POST | `/api/tasks` | Tạo task, `title` bắt buộc, tối đa 100 ký tự, trả 201 | Xong |
| PUT | `/api/tasks/{id}/complete` | Đánh dấu hoàn thành. Gọi lại nhiều lần vẫn trả 200. Không có thì trả 404 | Xong |
| DELETE | `/api/tasks/{id}` | Xóa task, trả 204. Không có thì trả 404 | Xong |
| GET | `/api/tasks/count` | Trả số lượng task, dạng `{"count": 3}` | Chưa làm |