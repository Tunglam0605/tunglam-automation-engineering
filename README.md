# Tùng Lâm Automation Engineering Skill — v2.3.0

Bộ Agent Skill cá nhân dành cho Codex, dùng một tên gọi cho nhiều workflow engineering. Skill hướng dẫn cách làm việc; `AGENTS.md` của từng repo giữ các contract và quy định riêng. Không tự cấp quyền truy cập, push, flash hoặc OTA.

Từ v2.2.0, STYLE-06 quy định khối Doxygen đầu mỗi file thư viện C/C++ viết tay. Xem [mẫu cho source và header](references/03-coding-standard.md#1-file-và-phân-nhóm).

## Cài đặt

Giải nén ZIP, chép **toàn bộ thư mục `tunglam-automation-engineering`** vào một trong hai nơi:

- Cá nhân Windows: `%USERPROFILE%\.agents\skills\tunglam-automation-engineering`
- Cá nhân Linux/macOS: `~/.agents/skills/tunglam-automation-engineering`
- Riêng repo: `<repo>/.agents/skills/tunglam-automation-engineering`

Phải thấy `SKILL.md` trực tiếp trong thư mục trên, không lồng trùng tên. Không ghi đè một bản skill đã chỉnh riêng nếu chưa backup/so sánh. Chỉ cần chọn một scope; tên trùng giữa các scope có thể hiện thành nhiều mục. Mở phiên Codex mới nếu skill chưa xuất hiện. Mỗi máy Windows/Linux chạy Codex cần có skill trong môi trường thực thi tương ứng; không mặc định đồng bộ.

## Gọi skill

Trong Codex CLI/IDE, dùng `$tunglam-automation-engineering` hoặc chọn từ `/skills`.

Ví dụ:

```text
$tunglam-automation-engineering
Rà soát và tái cấu trúc toàn bộ repository hiện tại theo phong cách của tôi.
Giữ nguyên nghiệp vụ và API. Build và regression test; báo rõ phần chưa nghiệm thu.
```

Hoặc: `Tùng Lâm Automation Mode — chuẩn hóa comment, cấu trúc và coding style toàn bộ firmware.` (có thể kích hoạt ngầm nếu Codex nhận diện mô tả; gọi `$...` để rõ ràng hơn).

## Thành phần

- `SKILL.md`: hợp đồng làm việc, điều phối workflow và Definition of Done.
- `references/`: 8 tài liệu chi tiết đọc theo nhiệm vụ.
- `assets/`: 4 mẫu project config, formatter và báo cáo. Không tự ghi đè file của dự án.
- `agents/openai.yaml`: metadata hiển thị, cho phép kích hoạt ngầm.

## Tự kiểm tra

Xem `references/07-examples.md` để thử cách skill phản ứng trong một repo test. Mẫu clang-format cần kiểm tra phiên bản thực tế trước khi dùng; nếu tool không hỗ trợ key nào, điều chỉnh mà vẫn giữ yêu cầu trình bày. Không copy nguyên ví dụ vào firmware đang vận hành.

Tài liệu định dạng và discovery: https://developers.openai.com/codex/skills (tài liệu Build skills).

## Cài trực tiếp từ GitHub (khuyến nghị)

Repository private: https://github.com/Tunglam0605/tunglam-automation-engineering

Máy cài cần Git và quyền đọc repository (ví dụ GitHub CLI đã đăng nhập đúng tài khoản). Không nhúng token vào URL. Cài một lần theo user scope, không clone skill vào từng dự án.

Windows PowerShell:

```powershell
$dest = Join-Path $HOME '.agents\skills\tunglam-automation-engineering'
if (Test-Path $dest) { throw 'Skill already exists; inspect before updating.' }
New-Item -ItemType Directory -Force (Split-Path $dest) | Out-Null
git clone https://github.com/Tunglam0605/tunglam-automation-engineering.git $dest
```

Linux/macOS:

```bash
dest="$HOME/.agents/skills/tunglam-automation-engineering"
mkdir -p "$(dirname "$dest")"
if [ ! -e "$dest" ]; then
  git clone https://github.com/Tunglam0605/tunglam-automation-engineering.git "$dest"
else
  printf '%s\n' 'Skill already exists; inspect before updating.'
fi
```

Xác minh `SKILL.md` nằm trực tiếp trong thư mục đích, mở phiên Codex mới và gọi `$tunglam-automation-engineering`. Skill cho phép kích hoạt ngầm theo mô tả, nhưng không bảo đảm được tự chọn cho mọi prompt. Nếu muốn ưu tiên mặc định cho mọi nhiệm vụ engineering, yêu cầu Codex bổ sung chỉ thị ngắn vào global `AGENTS.md` (giữ nguyên nội dung đang có), tham chiếu đúng skill này và tuân thủ contract từng repository.

Cập nhật: kiểm tra `git status`, remote và local changes trong thư mục skill. Chỉ khi working tree sạch và origin đúng repository này mới dùng `git pull --ff-only`. Có thể checkout tag `v1.0.0` để cố định phiên bản; khi nâng cấp cần chủ động chọn phiên bản mới. Không tự ghi đè chỉnh sửa riêng.

Mỗi máy hoặc môi trường thực thi Codex cần cài riêng. Không yêu cầu sửa mã nguồn dự án chỉ để cài skill.

## V2.0 — kiểm định theo Rule ID

Skill giữ tên cũ, tương thích cách gọi cũ. V2 thêm:
- `standards/ENGINEERING_RULES.md`: MUST/SHOULD/MAY, rule catalog và evidence.
- `platforms/REFERENCE_ARCHITECTURES.md`: SMALL/STANDARD/COMPLEX, ESP-IDF, STM32, Zephyr, ROS 2, PC/HMI.
- `checklists/QUALITY_GATES.md`: G1–G7.
- `assets/compliance-report.template.md`: báo cáo từng rule.
- `scripts/audit_project.py`: kiểm cấu trúc, direct include và format cơ học, chỉ đọc.
- `tests/test_audit_project.py`: self-test.

Ví dụ kiểm cơ học bằng Python 3.9+ (sửa manifest mẫu theo dự án thật, không dùng nguyên mẫu để kết luận):
```text
python scripts/audit_project.py <project-root> <project-contract.json> --formatter clang-format
python -m unittest discover -s tests -v
```

Exit 0 chỉ là các check cơ học đã chọn PASS; 1 có FAIL; 2 có BLOCKED/NOT RUN. Thiếu formatter không báo style PASS. Không suy ra comment đúng, ownership, dependency graph hoặc runtime từ script. Với migration/refactor lớn, Codex phải đọc rule catalog, chốt profile/tree trước code và báo compliance matrix sau kiểm thử.

Các bản cài trên máy khác cần cập nhật riêng từ GitHub sau khi phiên bản được push. Mở phiên Codex mới để tránh dùng context skill cũ.

## V2.1 ? Cohesion and functional commits

ARCH-13 and WORK-03 require cohesive business modules, minimal interfaces and functional commit boundaries. Preserve archived history before consolidation and verify behavior, build and regression from source. No fixed file/commit quotas.

## V2.3 — Bảng quyết định (STYLE-07)

Logic chỉ chọn kết quả theo điều kiện được viết thành bảng: cờ `const bool` tên nghiệp vụ, một điều kiện một dòng, cột căn thẳng, dòng mặc định ở cuối, comment tiếng Việt từng dòng, bọc `clang-format off/on`. Chi tiết, điều kiện áp dụng, ca không áp dụng và cách chuyển code cũ an toàn: [references/08-decision-table-style.md](references/08-decision-table-style.md). STYLE-07 là SHOULD; ngoại lệ ghi lý do.
