# Quality gates — dùng cho triển khai/refactor/migration đáng kể

Mỗi gate có scope, commit, evidence, status PASS/FAIL/NOT RUN/BLOCKED/NOT APPLICABLE. PASS yêu cầu bằng chứng trực tiếp; N/A có lý do. Không gộp PASS host thành release ready.

| Gate | Điều kiện qua | Rule |
|---|---|---|
| G1 Requirements | baseline, constraints, scope, tài liệu đã đọc, behavior parity, quyết định mở | WORK-01/02/03 |
| G2 Architecture | profile SMALL/STANDARD/COMPLEX, tree hiện tại/đích, module map, dependency graph, writer/API, task config, ngoại lệ | ARCH-01..13 |
| G3 Implementation | kiểm đường command/data/commit, driver/transport boundaries, queue, lock, fault/identity/time/auth | ARCH-03..08, RT-01/02, DATA-01, NET-01 |
| G4 Style | inventory mọi handwritten h/c/cpp trong scope, kiểm comment/ngữ nghĩa và format; không chỉ formatter | STYLE-01..07, TEST-02 |
| G5 Verification | build/profile, unit/host/integration/regression, resource/physical scope | TEST-01..03 |
| G6 Compliance | từng Rule ID applicable có evidence file:line/command/output; ghi ngoại lệ, reviewer nếu có | RELEASE-01/02 |
| G7 Handover | git baseline/HEAD/status, findings, residual risk, rollback, quyền release | RELEASE-01/02 |

## Review checklist chi tiết

Architecture: tree theo trách nhiệm; không task theo file; BSP không biết domain; driver device độc lập; shared bus owner; protocol tách transport; native không include legacy tùy tiện; chỉ public contract; kiểm tất cả writer, không chỉ thread name; config tập trung; giải thích ngoại lệ.

**G4 · STYLE-06** — Rà đầu từng file thư viện viết tay, cả source và header. Kiểm tra một khối Doxygen trước các chỉ thị tiền xử lý, đủ sáu thẻ theo mẫu, đúng tên file, tác giả, phiên bản, ngày, mô tả và bản quyền. Đối chiếu giấy phép dự án và ghi rõ ngoại lệ.

**G4 · STYLE-07** — Với mỗi chuỗi `if/else if` hoặc `switch` chỉ chọn kết quả (từ 3 nhánh), kiểm tra đã viết thành bảng quyết định hoặc có lý do không áp dụng. Bảng nằm trong `clang-format off/on`, có comment luật ưu tiên và dòng tiêu đề cột; bốn cột `return`, giá trị, `};`, `//` thẳng hàng; dòng mặc định ở cuối với `return` ngang lề `if`. Với code chuyển từ bản cũ: đối chiếu thứ tự ưu tiên trước/sau, test từng dòng, build không có `-Wmisleading-indentation`.

Style: file header tiếng Việt; từng struct/enum field; global/static/config/local quan trọng; contract public API; branch nghiệp vụ/timeout/recovery; Allman/brace; nhóm biến/dấu bằng/dấu phẩy/comment; naming và units; kiểm diff sau formatter. Kiểm cả file cũ thuộc scope nếu yêu cầu toàn repo.

Verification: parity matrix; normal/boundary/invalid; reboot/replay; concurrency, queue đầy, lost ACK; data integrity; admin auth và ACL; build config + symbol khác runtime; resource static khác heap/stack/jitter. Không flash/OTA nếu chỉ review/build.

## Quy tắc kết luận

- MUST FAIL/BLOCKED chưa được xử lý/chấp thuận → chưa đạt chuẩn liên quan.
- SHOULD không áp dụng → ghi rationale, rủi ro, quyết định.
- NOT RUN phần cứng → không claim hardware/release ready.
- Review-only không sửa findings; báo rõ và đề xuất test.
- Task nhỏ dùng subset rule phù hợp; không ép tạo report dài hay sửa AGENTS nếu ngoài scope.

**Anti-fragmentation gate (ARCH-13, WORK-03):** báo số module/file/public API trước/sau khi liên quan; mỗi ranh giới mới phải có lý do kỹ thuật. Rà wrapper/callback thừa, coupling và state ownership; không đặt quota file hoặc commit. Nếu consolidate, giữ archive ref, mapping phạm vi commit, kiểm tra tree, build từ source và regression mới; binary test cũ không chứng minh source mới. Không đổi scheduling/gate hoặc safety để giảm file.
