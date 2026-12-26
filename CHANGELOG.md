# Changelog

## v2.3.1
- STYLE-01: hàm, `if`, `for`, `while`, `case` một lệnh viết một dòng, không thêm `{}`; không bung code đang gọn; căn cột điều kiện, hành động, comment.
- Mẫu `assets/clang-format.example` bỏ `InsertBraces`, cho phép câu lệnh ngắn trên một dòng.

## v2.3.0
- Thêm STYLE-07 (SHOULD): viết logic chọn kết quả theo điều kiện thành bảng quyết định, cờ `const bool` tên nghiệp vụ, bảng tra `static const`.
- Thêm `references/08-decision-table-style.md`: điều kiện áp dụng, quy ước căn cột, `clang-format off/on`, dòng mặc định tránh `-Wmisleading-indentation`, quy trình chuyển code cũ giữ nguyên thứ tự ưu tiên.
- STYLE-01 có ngoại lệ duy nhất cho dòng bảng; mở rộng G4 và bảng prompt thử.

## v2.2.0
- Mở rộng STYLE-06 và bước kiểm tra G4 cho khối Doxygen đầu file thư viện C/C++.
- Thêm mẫu cho cả source và header, giữ thông tin tác giả và giấy phép theo từng dự án.

## v2.1.0
- Add mandatory ARCH-13: cohesive modules, justified boundaries, minimal public API.
- Add mandatory WORK-03: functional commits, archive baseline before consolidation, exact tree checks and fresh regression.
- Extend architecture guidance and quality gates; preserve realtime, ownership, behavior and safety.

## v2.0.0
- Bổ sung quy tắc MUST/SHOULD/MAY và Rule ID ổn định, quality gate G1–G7, compliance report có bằng chứng.
- Thêm kiến trúc tham chiếu theo quy mô và ESP-IDF/STM32/Zephyr/ROS 2/PC; làm rõ driver, protocol/transport, ownership, native/shared dependencies.
- Bổ sung audit read-only và self-tests; kết quả công cụ không thay semantic review.
- Giữ nguyên quy trình, coding standard, realtime/safety và verification V1; không buộc thêm task/component hoặc đổi API.
- Giữ tên skill và cách gọi cũ.

## v1.0.0
- Baseline engineering standard.
