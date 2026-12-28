---
paths:
  - "src/main/java/**/controller/**/*.java"
---
# Quy ước Controller
- Không chứa business logic, chỉ gọi Service
- Nhận và trả DTO, không trả trực tiếp class trong package `model`
- Request body luôn có `@Valid`
- Không `try/catch` để đổi HTTP status; ném exception có `@ResponseStatus`
