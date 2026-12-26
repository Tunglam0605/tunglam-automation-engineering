# Quy chuẩn kiểm định TLA v2.3

MUST = bắt buộc; SHOULD = mặc định phải làm, ngoại lệ ghi lý do và trade-off; MAY = tùy chọn. Các mã dưới đây là ổn định. Yêu cầu cụ thể của dự án có ưu tiên hơn mẫu; ngoại lệ MUST cần người dùng chấp thuận rõ, không được hạ thấp safety, quyền hạn hoặc tính trung thực. NOT APPLICABLE phải giải thích, không dùng để né rule.

| ID | Mức | Quy định | Bằng chứng tối thiểu |
|---|---|---|---|
| WORK-01 | MUST | Xác định scope, baseline, constraints, quyền hạn; đọc AGENTS và references liên quan. Review chỉ đọc. | Baseline, file đã đọc, phạm vi |
| WORK-02 | MUST | Bảo toàn behavior, API, pin, ABI, dữ liệu, partition, timing đã cam kết; không tự đổi nghiệp vụ. | Parity matrix, diff, test |
| ARCH-01 | MUST | Chốt module graph, dependency, cây thư mục và ownership trước khi refactor/triển khai lớn. | Tree mục tiêu, data flow |
| ARCH-02 | MUST | Dự án nhiều nhóm chức năng phải phân thư mục theo trách nhiệm; không dồn toàn bộ nghiệp vụ, driver, protocol, task vào một component phẳng. Giữ framework native. | Tree thực, vai trò từng nhóm, build |
| ARCH-03 | MUST | Tách App/Domain khỏi BSP/Driver; dependency hướng từ app xuống interface, không có dependency ngược nghiệp vụ. | Build graph, include audit |
| ARCH-04 | MUST | State nghiệp vụ có một owner thực thi và một đường mutation được kiểm soát; consumer chỉ đọc snapshot hoặc gửi event/command. Không expose mutable state tùy tiện. | Writer inventory, API, call paths |
| ARCH-05 | MUST | Với hệ nhiều nguồn lệnh hoặc FSM nghiệp vụ, có Logic Center/Logic owner rõ; gateway không tự bypass quyết định. Không bắt buộc class hoặc task riêng nếu module đủ nhỏ. | Command → logic → execution → feedback |
| ARCH-06 | MUST | Driver thiết bị quản lý frame/register/checksum/init/read/write, không biết nghiệp vụ; board integration quản lý mapping/bus/handle. | API, include direction |
| ARCH-07 | SHOULD | Tách driver của thiết bị độc lập dù chung bus; share bus owner/lock, không nhân bản handle. | Driver tree, bus ownership |
| ARCH-08 | MUST | Giao thức ứng dụng (parse/validate/serialize/contract) tách khỏi transport vật lý; cùng protocol dùng nhiều transport nếu cần. | API, mapping, regression |
| ARCH-09 | MUST | Không để native implementation phụ thuộc cây legacy chỉ vì tái dùng header; chuyển phần thuần dùng chung vào module shared rõ hoặc khai báo ngoại lệ có migration plan. | CMake/include paths, parity |
| ARCH-10 | SHOULD | Tập trung config task: name, stack (đơn vị), priority, affinity, period/timeout; không ép 1kHz hoặc thêm task theo số file. | Config, task table |
| ARCH-12 | MAY | Tạo component riêng, abstraction hoặc design pattern nếu có nhu cầu reuse/variation thật và chi phí hợp lý. | Rationale và dependency |
| ARCH-11 | MUST | Hạn chế public API, giữ private state và contracts, phân biệt module logic với execution context. | Headers, writer map |
| ARCH-13 | MUST | Ưu tiên module kết dính theo nhóm nghiệp vụ, cùng owner và cùng lý do thay đổi. Không tách file/header/wrapper/callback chỉ để đạt SOLID hoặc tạo commit nhỏ. Tách khi có lý do rõ về realtime, ownership, hardware boundary, reuse, testability hoặc độ phức tạp. Giữ API public tối thiểu. | Module map, lý do tách/gộp, dependency trước/sau |
| WORK-03 | MUST | Commit theo chức năng có thể review và build; gộp các bước triển khai vụn phụ thuộc nhau. Trước khi rút gọn lịch sử, giữ nhánh/tag baseline, làm trên nhánh riêng, kiểm tra tree và nghiệm thu; không force push. Không áp hạn mức số commit cứng. | Archive ref, mapping commit, build/test |
| STYLE-01 | MUST | C/C++ handwritten: 4 spaces, Allman cho khối nhiều lệnh; hàm/if/for/while/case một lệnh vừa một dòng thì viết một dòng, không thêm {}; không bung code đang gọn thành nhiều dòng; mỗi khai báo một dòng, nhóm chức năng có khoảng trắng; giữ constraint toolchain. | Format check và đọc diff |
| STYLE-02 | MUST | Căn tên biến khi hợp lý, dấu =, trailing comments, macros/initializers theo nhóm; dấu phẩy cuối dòng, không căn xuyên nhóm. | Source review sau formatter |
| STYLE-03 | MUST | Comment tiếng Việt có nghĩa cho từng field struct/enum nghiệp vụ, macro config, module/global/static, local quan trọng; đơn vị/range/sentinel/ownership nếu cần. | Kiểm tra cả header và source |
| STYLE-04 | MUST | Public API có contract input/output/error/side effects/context; private helper phức tạp và branch nghiệp vụ/timeout/recovery có giải thích vì sao. | Header và call path review |
| STYLE-05 | MUST | Naming nhất quán theo framework/project, rõ trách nhiệm; private/static, const, enum/struct; không đổi public API tùy ý. | Symbol/diff review |
| STYLE-06 | MUST | Đặt một khối Doxygen đầu mỗi file thư viện C/C++ viết tay theo mẫu mục 1 của `references/03-coding-standard.md` với @file, @author, @version, @date, @brief và @attention. Tôn trọng tác giả, bản quyền và giấy phép hiện có. File C/C++ quan trọng khác giữ @file và @brief tiếng Việt. Phân nhóm khai báo, helper và API rõ ràng. | Rà đầu từng source và header trong phạm vi, đối chiếu metadata với dự án |
| STYLE-07 | SHOULD | Logic chỉ chọn kết quả theo điều kiện (từ 3 nhánh cùng dạng, ưu tiên theo thứ tự dòng, điều kiện không side effect) viết thành bảng quyết định theo `references/08-decision-table-style.md`: cờ `const bool` tên nghiệp vụ, bảng bọc `clang-format off/on`, comment luật ưu tiên, dòng tiêu đề cột, cột căn thẳng, dòng mặc định ở cuối, comment tiếng Việt từng dòng. Chuyển code cũ phải bảo toàn thứ tự ưu tiên và hành vi. Không áp dụng cho nhánh nhiều lệnh, có side effect, ISR hoặc safety cần giải thích từng bước. | Bảng trước/sau, test từng dòng, lý do nếu không áp dụng |
| RT-01 | MUST | Với RTOS: task ownership, stack units, timing, queue capacity/overflow, lock order, freshness và blocking policy rõ. | Task/IPC matrix, timing evidence |
| RT-02 | MUST | Khi có safety/actuator: ưu tiên inhibit/fail-safe, không tự chạy lại; phân biệt lệnh và feedback. | Fault/timeout tests, hardware gate |
| DATA-01 | MUST | Durable storage trước success ACK nếu nghiệp vụ yêu cầu; xác định authoritative data, sequence, rollback/replay, power-loss và identity lifecycle. | Transaction path, failure tests |
| NET-01 | MUST | Phân biệt transport/session/auth; quyền quản trị không dựa chỉ vào topic/prefix; bảo vệ secrets, validate payload, timeout/retry/dedup. | Access matrix, negative tests |
| TEST-01 | MUST | Build/test target/profile ảnh hưởng; phân biệt host/source/build/HIL/bench; không suy diễn từ symbol/map hay test cũ. | Command, exit, commit, profile |
| TEST-02 | MUST | Rà toàn bộ file trong scope cả h/c; formatter không thay semantic review. | File inventory, review findings |
| TEST-03 | MUST | Resource/timing theo mức có thể đo; ghi NOT RUN/BLOCKED nếu chưa có số. | Size/map, stack/heap/jitter nếu đo |
| RELEASE-01 | MUST | Báo rule-by-rule evidence, exception, unresolved findings; không release/push/flash nếu chưa có quyền. | Compliance matrix, git status |
| RELEASE-02 | SHOULD | Có independent review cho migration/refactor lớn; giữ baseline/rollback. | Review report, baseline ref |

Không tự gán PASS cho rule chỉ vì có thư mục, có class, có symbol, chạy formatter hay build thành công. Dự án có nhiều service nhưng một Logic Task vẫn hợp lệ; phân chia module không đồng nghĩa thêm task hoặc component. Không tạo folder trống, interface giả, factory vô ích. Đối chiếu profiles trong `platforms/REFERENCE_ARCHITECTURES.md` và chi tiết V1 trong `references/`.
