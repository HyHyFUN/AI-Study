---
paths:
  - "src/test/java/**/*.java"
---
# Quy ước test
- Tên test: `method_condition_expectedResult`
- Service: unit test thuần, không khởi động Spring
- Controller: `@WebMvcTest` và `@MockBean` cho Service
- Mỗi endpoint có ít nhất một test thành công và một test lỗi
