# Realtime, concurrency, safety và robustness

## 1. Timing là constraint, không phải khẩu hiệu

Xác định mỗi execution context: task/ISR, trigger, period, priority, deadline, worst-case execution time (WCET), stack, blocking budget, input freshness, output fail-safe. Tần số 1 kHz chỉ là ví dụ cho một số control loop STM32, không áp dụng cho mọi dự án. Sensor 20 Hz, network 10 Hz, UI vài Hz có thể phù hợp tùy dữ liệu; phải đọc baseline và yêu cầu.

| Context | Trách nhiệm | Period/trigger | Deadline | IPC | Blocking max | Owner |
|---|---|---|---|---|---|---|
| Control | thực thi setpoint | TBD | TBD | latest snapshot | TBD | output command |
| Logic | state/arbitration | TBD | TBD | event | TBD | state/mode |
| Sensor | sample/filter | TBD | TBD | measurement | TBD | sensor data |
| Gateway | giao thức | TBD | TBD | queue/event | TBD | receive buffer |

Điền số liệu thật, không biến TBD thành PASS. Lấy timestamp theo monotonic timebase, xử lý tick wrap và đơn vị. Khi dùng delay-until, kiểm tra overrun; không dùng delay tương đối tích lũy drift khi yêu cầu period chính xác. Không tự đổi tick rate/priority/timing khi refactor. Thuật toán phụ thuộc dt phải xem xét jitter, saturation, anti-windup và sensor validity.

## 2. IPC đúng ngữ nghĩa

| Primitive | Dùng khi | Cần tránh |
|---|---|---|
| Queue/FIFO | command/event có thứ tự, cần lưu history | mất lệnh khi đầy; copy lớn trên đường realtime |
| Mailbox/latest snapshot | setpoint/measurement mới nhất | dùng FIFO cũ khiến setpoint stale |
| Mutex | bảo vệ tài nguyên/state chung; ownership | ISR; giữ lock qua network/Flash; lock-order inversion |
| Semaphore | báo có tài nguyên/sự kiện, đếm | dùng binary semaphore thay mutex mà bỏ qua ownership/priority inheritance |
| Task notification | tín hiệu trực tiếp task, nhanh gọn | nhiều consumer hoặc semantics đếm/bit không phù hợp |
| Event group/flags | đồng bộ điều kiện/sự kiện | hiểu sai clear-on-exit hoặc API ISR |
| Atomic/critical section | cập nhật nhỏ, bounded | coi volatile là thread-safe; giữ critical section quá lâu |

Chỉ dùng API ISR-safe (`...FromISR` và yield đúng RTOS khi cần). ISR ngắn, không blocking, không logging/Flash/network, không lấy mutex thường; chuyển việc nặng về task. Kiểm tra ưu tiên ngắt và RTOS interrupt ceiling. Snapshot nhiều trường phải coherent: mutex bounded, double buffer có giao thức ownership/publish đúng, atomic/critical section phù hợp. Double buffer đơn thuần không bảo đảm an toàn nếu reader còn giữ buffer bị writer ghi lại. Xác định lifetime, lock order, priority inversion, deadlock, race, lost event. Không dùng `volatile` thay đồng bộ.

## 3. Control path

- Control nhận setpoint được cấp quyền, xác thực range, sequence, freshness và feedback hợp lệ. Không chạy dựa trên command hết hạn. Local inhibit không phụ thuộc phản hồi chậm từ network/Logic Center.
- Tách ramp/profile vận hành bình thường khỏi emergency/fault response. Không chờ ramp nếu thiết kế safety yêu cầu ngắt ngay. Định nghĩa saturation, acceleration, direction reversal, brake/coast theo driver thật; không suy đoán mã lệnh phanh.
- Không đưa Flash erase/write, OTA, MQTT/HTTP blocking, print/log blocking vào đường điều khiển. Định lượng thời gian chờ bus/driver/lock, có timeout/fault policy. Không tự thay mutex thành queue khi chưa đối chiếu semantics.
- Khi watchdog/freshness hết hạn, chặn đầu ra trước theo đường bảo vệ đã thiết kế, báo Logic Center, ghi reason. Khi lỗi được xóa, cần điều kiện restart hợp lệ; không tự resume chuyển động nguy hiểm.

## 4. Safety và fault ownership

Phân biệt STOP, FAULT, E-STOP, disabled/interlock, timeout. Định nghĩa bảng transition và quyền reset, trạng thái mặc định khi boot, reset, brownout hoặc mất kết nối. Safety hardware độc lập cắt năng lượng khi thiết kế yêu cầu; phần mềm ghi state, xác nhận quyền, không thay thế E-STOP vật lý. Nhả E-STOP không đồng nghĩa START. Không vô hiệu hóa safety để test PASS, không tự chạy actuator thật, không tuyên bố safety-rated nếu chưa đánh giá theo chuẩn áp dụng.

Với mỗi lỗi: Detection → Classification → Safe response → Reporting → Recovery condition. Phân biệt lỗi latching và transient. Giữ nguyên hành vi baseline trong refactor; nếu phát hiện thiết kế cũ có rủi ro, lập vấn đề và chặn nghiệm thu phù hợp, không che giấu. Đặc biệt rà khởi động motor/servo, limit switch, active level, pull-up/down, debounce, mất encoder/IMU, zero output, watchdog, session stale, mất nguồn và khôi phục.

## 5. OTA và persistence

Phân tích flash map, bootloader contract, image size, signature/hash, authentication, transport, power loss, slot selection, version policy, rollback/confirmation nếu có. Hai slot không tự chứng minh rollback hoạt động. Không đổi partition/ABI/persistent blob tùy tiện; kiểm tra size, offset, alignment, version, endian, CRC nếu có. Test NVS corrupt/missing và migration có recovery. OTA phải có precondition an toàn, không flash khi actuator đang được cấp quyền nếu thiết kế cấm. Gateway OTA server không thay bootloader.

## 6. Định lượng nghiệm thu

Đo period, jitter, WCET, deadline miss, stack high-water mark (đơn vị word/byte theo API), CPU load, IRQ latency, queue overflow, end-to-end latency và fail-safe latency nếu có thiết bị. Đo under load (network, telemetry, sensor bus, fault). Ghi phương pháp, thời gian, target, commit, worst-case đã quan sát, giới hạn phương pháp. Không gọi observed maximum là WCET tuyệt đối. Nếu chưa đo, ghi NOT VERIFIED; không áp đặt ngưỡng tùy tiện.
