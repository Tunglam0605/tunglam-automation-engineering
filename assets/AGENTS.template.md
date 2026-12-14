# Project engineering contract

> Mẫu điền theo repository, không copy đè AGENTS.md đang có. Áp dụng skill `tunglam-automation-engineering` cho công việc engineering.

## Project facts (xác minh trước khi điền)
- Product / purpose: TBD
- Board / MCU / SDK / toolchain / targets: TBD
- Build / test commands: TBD
- Timing / memory / protocol / deployment constraints: TBD
- Baseline behavior / compatibility: TBD

## Architecture and ownership
- Module graph: TBD
- State/mode owner: TBD
- Actuator owner / independent inhibit: TBD
- Command and feedback contracts: TBD
- Execution context / IPC / lock order: TBD

## Project-specific rules
- Không đổi behavior, public API, enum values, pin mapping, ABI, Flash/NVS/OTA contract nếu chưa được yêu cầu.
- Quy tắc generated code và board-specific code: TBD
- C/H: comment tiếng Việt, mỗi biến có nghĩa một dòng, căn dấu bằng/comment theo nhóm, 4 spaces/Allman nếu toolchain cho phép.
- Safety and hardware restrictions: TBD. Không flash/OTA/chạy actuator ngoài quyền đã giao.
- Git/branch/release policy: TBD. Không tự merge main hoặc force push.

## Verification gates
- Format/lint: TBD
- Build profiles: TBD
- Unit/host/regression: TBD
- Hardware/acceptance: TBD
- Evidence and unresolved risks: TBD

## TLA v2.0 compliance
- Complexity profile (SMALL/STANDARD/COMPLEX) / rationale: TBD
- Target tree, module roles, shared/legacy boundary: TBD
- Rules: standards/ENGINEERING_RULES.md; deviations and approved exceptions: TBD
- Quality gates G1–G7 and compliance evidence location: TBD
- Review-only không tự chỉnh repo; formatter không thay semantic style review.
