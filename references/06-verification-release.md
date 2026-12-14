# Kiểm chứng, báo cáo và release gate

## 1. Mức độ bằng chứng

| Mức | Chứng minh | Không chứng minh |
|---|---|---|
| Source review | đường gọi, logic, dependency được đọc | firmware chạy đúng |
| Format/lint | convention hoặc rule đã kiểm | correctness/đủ comment nghiệp vụ |
| Build | target/toolchain biên dịch link thành công | behavior, timing vật lý |
| Unit/host | thuật toán/FSM/contract trong môi trường test | driver, wiring và waveform thực |
| Integration/regression | các module/hành vi trong phạm vi test | mọi failure mode hoặc production ready |
| SIL/HIL | môi trường mô phỏng/hardware-in-loop xác định | toàn bộ vận hành thực tế nếu chưa thử |
| Bench/system | kết quả trên hardware/máy thật theo test plan | safety certification hoặc mọi điều kiện ngoài test |
| Release ready | mọi gate đã thống nhất đạt, rủi ro được xử lý/chấp nhận | bảo đảm tuyệt đối |

Trạng thái dùng PASS/FAIL/NOT RUN/BLOCKED/NOT APPLICABLE. Chỉ ghi PASS khi có output/quan sát thật gắn với phiên bản hiện tại. Build của commit trước không đại diện commit mới. Không tạo log giả, không lấy test tên đẹp làm kết quả. Tool lỗi/permission/cache conflict: báo BLOCKED, xác minh profile riêng; không suy diễn binary tồn tại nghĩa là build thành công.

## 2. Test matrix theo dự án

Baseline và target phải cùng điều kiện so sánh khi có thể. Ghi commit, toolchain, profile, command, exit code, output/link evidence. Build tất cả target/profile có ảnh hưởng (ví dụ F4/H7, SAFE/FULL/BENCH). Nếu cache dùng chung, thực hiện tuần tự và xác minh actual profile; dùng build dir riêng khi phù hợp. Không flash nếu chỉ được giao build.

Kiểm tra có chọn lọc theo phạm vi:
- Pure algorithm: normal, boundary, saturation, sign, zero, invalid range, overflow/precision, deterministic output.
- FSM: tất cả transition, cancel/STOP ở từng pha, duplicate/stale command, wrong mode, timeout, boot/reset/recovery, invalid state.
- Protocol: frame/CRC/endian/enum/byte layout, message contract, retry/duplicate, partial read, loss/disconnect, sequence.
- Concurrency: stale data, queue full, reader/writer consistency, priority inversion, resource exhaustion, ISR edge/bounce.
- Safety: loss of command, sensor fault, hardware interlock, E-STOP release without START, gate priority, fault latch. Test mô phỏng trước; hardware chỉ khi được phép, có điều kiện an toàn.
- Storage/OTA: layout v1 compatibility, missing/corrupt data, save failure, image size, interrupted download/power loss, verification/rollback nếu hỗ trợ.
- UI: session ownership, offline state, repeated input, delayed response vs STOP, user-facing message, no unsafe command.

## 3. Style verification

Chạy formatter dry-run/lint (phiên bản phù hợp), `git diff --check`, UTF-8/LF theo scope; review bằng mắt comment cột, nhóm khai báo, brace, public contracts, enum/struct fields, macro, branch logic. Không chỉ xác minh format mà bỏ sót semantic comment. Kiểm tra diff có code generated/vendor, secrets, artifacts ngoài phạm vi không. Đọc lại source sau tool biến đổi để xác minh comment đúng implementation. Kiểm tra build sau style pass.

## 4. Resource và realtime

So sánh Flash, RAM/map, stack/CPU, period/jitter/WCET observed, communication throughput, fail-safe latency nếu có. Ghi đơn vị và điều kiện đo. Nếu chỉ có `.bin` size, không suy ra RAM hoặc stack. Nếu không đo hardware, ghi NOT RUN và hướng kiểm chứng, không chấm % tùy ý.

## 5. Release gate và bàn giao

- Review diff độc lập khi khả thi. Tài liệu kiến trúc, build, config, protocol, changelog phải đúng implementation. Chỉ cập nhật AGENTS/project config khi nằm trong scope.
- Xác minh working tree, branch, HEAD, remote ref sau push nếu được phép. Không claim pushed nếu chỉ local commit. Không claim clean nếu còn file untracked. Không auto merge main hoặc release khi chưa có quyền và gate cần thiết.
- Nêu blocker, thay đổi quyết định theo giả định, behavior được giữ, rủi ro còn lại. Giữ baseline rollback phù hợp.
- Dùng [mẫu báo cáo](../assets/verification-report.template.md) nếu nhiệm vụ dài; task nhỏ chỉ cần kết quả và giới hạn chính.

## 6. Quality Gate V2
Thực hiện [G1–G7](../checklists/QUALITY_GATES.md) và báo cáo [compliance matrix](../assets/compliance-report.template.md) theo [Rule ID](../standards/ENGINEERING_RULES.md). MUST FAIL/BLOCKED chưa giải quyết hoặc chưa có ngoại lệ hợp lệ thì không báo đạt chuẩn. Hardware NOT RUN không đồng nghĩa host fail, nhưng không được báo release ready. Audit tự động chỉ là một phần bằng chứng.
