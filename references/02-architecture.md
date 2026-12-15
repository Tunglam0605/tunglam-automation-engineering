# Kiến trúc, SOLID và ownership

## 1. Nguyên tắc

Tổ chức theo trách nhiệm, dependency và execution context, không theo số lượng file. Kiến trúc tham chiếu cho robot đa nguồn lệnh:

```text
PC / SBC / ROS 2 / HMI
           |
           v
Gateway / Protocol -> Logic Center -> Control / Execution -> BSP / Driver -> Hardware
                          ^                  ^                                 |
                          |                  |                                 |
                       State / measurement <- Sensor / feedback <-------------+
                          |
                          +-> Snapshot -> Telemetry / Diagnostics
Safety hardware -------------------------------> Power inhibit
Safety software -> Logic event + local output inhibit (bounded)
```

Đường phản hồi trên chỉ minh họa; chỉ cấp dữ liệu cần thiết cho từng consumer. Không tạo một task cho mỗi module. Cấu trúc logic không đồng nhất với scheduling.

| Module | Sở hữu | Không làm |
|---|---|---|
| Gateway | parsing, CRC/checksum, validation, chuẩn hóa command, session/transport | không trực tiếp viết actuator/state nghiệp vụ |
| Logic Center | state/mode, quyền vận hành, arbitration, FSM, policy, setpoint | không chứa toàn bộ thuật toán/driver/HTTP implementation |
| Control | thuật toán, thực thi setpoint còn hiệu lực, limit, local inhibit, output command | không tự cấp nhiệm vụ cấp cao |
| Sensor | lấy mẫu, calibration, unit, timestamp/validity, filter | không tự điều khiển cơ cấu, trừ bảo vệ được thiết kế rõ |
| BSP/Driver | pin/clock/peripheral, driver transport, read/write/init, hardware errors | không quyết định nhiệm vụ ứng dụng |
| Services | OTA, NVS, configuration, logging, network, telemetry | không block control path |

Safety là ngoại lệ có chủ đích với ownership đầu ra: hardware cut và local inhibit được phép chặn chuyển động độc lập; không tự cấp quyền chạy. Gửi lỗi về Logic Center để chốt trạng thái. Không coi software là thay thế thiết bị an toàn bắt buộc.

## 2. Data ownership

Dùng enum cho trạng thái loại trừ lẫn nhau, bitmask cho điều kiện lỗi độc lập thực sự. Một owner ghi state nghiệp vụ, các consumer đọc snapshot hoặc nhận event. Không nhân bản state có thể mâu thuẫn. Tách command, setpoint, measurement, config, diagnostics. Ghi đơn vị, range, frame, timestamp, sequence, validity, freshness và sentinel trong contract nếu cần. Tách desired/commanded/applied/measured: PWM lệnh không phải RPM đo; pose quan sát không đồng nghĩa quyền di chuyển.

Chọn FIFO cho event không được mất; mailbox/latest snapshot cho dữ liệu thay thế được; có policy khi queue đầy. Không dùng global mutable state xuyên module tùy tiện. Logic Center có thể chia policy/FSM/arbitration riêng nhưng owner quyết định vẫn rõ. Giữ transaction/state nhất quán khi nhiều nguồn command cạnh tranh.

## 3. SOLID trong C/C++

- SRP: mỗi module một trách nhiệm chính; không trộn parsing, nghiệp vụ, driver, lưu flash trong cùng hàm.
- OCP: mở rộng qua config hoặc interface ổn định nếu có variation thật. Không thêm factory/wrapper chỉ để có design pattern.
- LSP: implementation thay thế phải cùng contract về đơn vị, error, timing, ownership, side effect; cùng chữ ký không đủ.
- ISP: API nhỏ cho đúng consumer; không expose register, internal state không cần thiết.
- DIP: logic phụ thuộc interface ổn định, không chi tiết board. C có header + implementation chọn khi build, function pointers/ops khi có nhu cầu runtime; không cần OOP giả lập cho mọi module.

BSP quản lý board integration và mapping; reusable device driver quản lý giao thức/thiết bị. Driver có thể nằm trong `BSP/Drivers` nếu chỉ phục vụ board, hoặc component `drivers/` riêng nếu dùng lại nhiều board hoặc framework yêu cầu. Không tách chỉ vì tên thư mục. Chọn nơi phù hợp quyền sở hữu và dependency.

## 4. Cây thư mục tham chiếu

```text
App/
  Logic/        # FSM, policy, arbitration
  Control/      # algorithm, execution
  Sensors/      # acquisition orchestration
  Gateway/      # command adapters
  Services/     # storage, OTA, diagnostics
  Tasks/        # RTOS entry points, composition
Platform/
  BSP/          # board integration, hardware interface
  Drivers/      # reusable device drivers (if justified)
  Boards/       # pin mapping, build targets
Middleware/    # protocols and algorithms reused across apps
Config/
Tests/
Tools/
Docs/
```

Đây là ví dụ; ưu tiên framework-native. ESP-IDF dùng components; Zephyr dùng app/boards/drivers/devicetree/Kconfig; ROS 2 dùng package boundaries. Với MCU nhỏ, `App`, `BSP`, `Lib` có thể đủ. Không tạo folder trống chỉ để giống mẫu. Không đổi path làm hỏng toolchain/IDE, code generation, test hoặc documentation links.

## 5. Checklist kiến trúc

- Ai có quyền thay đổi mode/state và ai phát output? Có trường hợp bypass không?
- Từ command đến hardware và feedback trở về có truy vết được không?
- Dependency có vòng hoặc app phụ thuộc register/board không cần thiết không?
- Có khả năng test thuật toán/FSM không hardware không?
- Có state duplication, blocking, queue overflow, race, stale data hoặc safety recovery mơ hồ không?
- Nếu thay board/driver, cần sửa bao nhiêu module? Nếu abstraction không có lợi ích, giữ đơn giản.

## 6. Quy định V2
Áp dụng ARCH-01..11 trong [rule catalog](../standards/ENGINEERING_RULES.md). Cây thư mục ở trên là mẫu chung; chọn profile và cây native tương ứng trong [reference architectures](../platforms/REFERENCE_ARCHITECTURES.md). STANDARD/COMPLEX bắt buộc phân nhóm theo trách nhiệm đang có; ngoại lệ phải ghi rõ lý do. Single execution context không đồng nghĩa quyền mutation được kiểm soát. Driver device, shared bus, transport/protocol và legacy/shared dependency cần review riêng. Không thêm folder/task/component vô nghĩa.

## 7. Kết dính module và chống phân mảnh (V2.1)

**Kiến trúc phân tầng rõ ràng, module có tính kết dính cao, ít phụ thuộc chéo, API vừa đủ, ưu tiên realtime và khả năng bảo trì. Áp dụng SOLID có chọn lọc, không chia nhỏ chỉ để đạt SOLID.**

- Một module có thể chứa nhiều helper, stage hoặc FSM nhỏ cùng nghiệp vụ/owner. Dùng hàm static và section rõ ràng trước khi tạo file/header mới; không lấy số dòng làm tiêu chí bắt buộc. Không tạo pass-through wrapper, callback hoặc interface chỉ để chuyển tiếp lệnh nội bộ không có biến thể thật.
- Tách khi có ranh giới phần cứng, scheduling/ISR, quyền ghi state, dependency độc lập, reuse hoặc lợi ích kiểm thử rõ. Giữ BSP/driver, transport/protocol và safety/realtime boundaries theo contract, không gộp cơ học vì cùng thư mục.
- Đánh giá module theo cohesion, coupling, public API, dependency graph và khả năng truy vết nghiệp vụ. Ví dụ VDA có thể tổ chức Adapter, Protocol, Communication, Route, Action, Report, IPC; Logic Center có thể tổ chức Movement, Feedback, Charge, Lift, Output, Request. Đây là gợi ý, không phải số file bắt buộc.
- Khi hợp nhất, bảo toàn tên API cần dùng, behavior, wire ABI, timer, ownership, gate và test coverage; chỉ thu hẹp API private sau khi rà consumer. Không sửa nghiệp vụ dưới tên refactor.
- Commit là đơn vị chức năng review được, không phải một file hay một helper. Giữ baseline đầy đủ trên nhánh archive khi được yêu cầu rút gọn; kiểm tra từng checkpoint, không rewrite nhánh đang chia sẻ. Không gộp các dependency không liên tiếp bằng cherry-pick mù.
