# PLAN_THEME_P0_20261229 — Phase 0: Token SSOT, hợp nhất focus, pill purple/gray

> **Ngày:** 2026-12-29 · **Repo:** `vietdungiitb/SanpraThemev16` · **Nhánh:** `feat/theme-p0-focus-pill-20261229`
> **Measured-at SHA:** Sanpra `a2dbbf5938fdf57938a0348cca567a2c40e725d8` (`origin/vietnam-clean`, khớp pin ERP `ops/versions.env:90`)
> **Cơ sở:** `docs/AUDIT_THEME_LICHTRONG_UPGRADE_20261229.md` (ERP) + thẩm định `PM-SB-174` (`THM-AUD-01..06`)
> **Đã đọc lessons:** `docs/lessons/README.md`, `02-trich-dan.md`, `22-deploy-code-khac-deploy-ui.md`, `61-assertion-khong-the-do-test-xanh-vi-cau-trua.md`, `93-checkout-lac-hau-lam-plan-audit-tu-choi.md`, `99-so-trong-doc-phai-ke-sha-va-do-lai-o-sha-cuoi.md` (ERP repo)

## 1. Baseline đã đo tại SHA trên (không suy diễn)

- `python -m pytest tests -q` → **320 passed, 11 failed** (fail sẵn, không thuộc Phase 0): `test_icon_rail` (2), `test_navigation_routing` (2), `test_overview_rail_route` (1), `test_overview_shell_fix` (1), `test_rail_reliability` (1), `test_test_files_utf8` (1), `test_theme_studio` (1), `test_ui_p2b_heading` (1), `test_workspace_editorjs_popover_css` (1) — đều là guard version-pin/route có từ trước.
- `node --test tests/chart_runtime.test.js tests/dark_mode.test.js tests/grid_row_slide_panel.test.js tests/smart_home_ops.test.js` → **24/24 pass**. (`node --test tests/` chạy thư mục sẽ fail giả — phải gọi tường minh từng file `.test.js`.)
- Guard token: `tests/test_hex_tokens.py` khóa đúng **253** token `--sanpra-c-*`, 0 hex literal ngoài block `:root` đầu của `sanpra_uiv16.css`.

## 2. Phạm vi Phase 0 (chốt theo PM-SB-174/THM-AUD-02,03,05)

### 2.1 — Hợp nhất focusring về `--st-focus` (theme_engine đã phát sẵn)

`theme_engine.py:965,1006` phát `--st-focus` (`config["focus_color"]`, mặc định `#B35200`) và `--st-focus-width` trong `<style id="st-dynamic-theme">` chèn sau `app_include_css` (`www/desk.html:109`). Việc:

1. `sanpra_uiv16.css:369` — đổi định nghĩa `--st-shadow-glow`:
   `0 0 0 var(--st-focus-width, 3px) color-mix(in srgb, var(--st-focus, var(--st-accent)) 20%, transparent)`
   (fallback `--st-accent` giữ nguyên khi theme engine tắt/không phát biến).
2. `sanpra_uiv16.css:814-821` (`.form-control:focus, input:focus, …`): `border-color: var(--st-focus, var(--st-accent)) !important` — giữ `box-shadow: var(--st-shadow-glow) !important`.
3. `sanpra_uiv16.css:855-868` (light inputs): `border-color: var(--st-focus, var(--st-accent)) !important`; `box-shadow: var(--st-shadow-glow) !important` (thay ring `color-mix(--st-accent 16%)` hiện tại).
4. `polish.css:154-167`:
   - `:focus-visible`: giữ ring 2 lớp nhưng lớp ngoài dùng `color-mix(in srgb, var(--st-focus, var(--st-brand)) 35%, transparent)` với offset `calc(2px + var(--st-focus-width, 3px))`.
   - `input/select/textarea.form-control:focus`: `border-color: var(--st-focus, var(--st-brand)) !important`, `box-shadow: var(--st-shadow-glow) !important` — **B3-A cascade:** bản main (`sanpra_uiv16.css:814-821,855-868`) có `!important` nên rule polish không `!important` sẽ thua dù nạp sau; cố ý nâng polish lên `!important` để cặp border/glow nhất quán ở mọi bề mặt (cả hai nay cùng token `--st-focus` nên thắng/thua không đổi màu, nhưng rule phải có hiệu lực thật khi main bị gỡ/đổi sau này).
5. `polish.css:847-851` (list filter focus): xoá `rgba(138, 100, 27, 0.15)`; `border-color: var(--st-focus, var(--st-accent)) !important`; `box-shadow: var(--st-shadow-glow) !important`; `background: var(--st-card-bg, var(--edu-white)) !important` (chỉ đổi 2 dòng màu/ring + background token hoá như trên, không đụng layout).
6. Kiểm kê mọi nơi dùng `var(--st-shadow-glow)` — tại HEAD này đúng **3 điểm**: `sanpra_uiv16.css:698` (navbar search), `:819` (input focus, đã gồm ở mục 2), `:2562` (`#st-options-search:focus`). **B3-A scope:** hai điểm ngoài Desk Form (`:698` border ở `:697`, `:2562` border ở `:2561`) hiện cứng `var(--st-accent)` — đổi token glow mà giữ border accent sẽ lệch cặp; Phase 0 sửa luôn 2 border-color này sang `var(--st-focus, var(--st-accent))` để cả hệ focus một token. Block `:855-868` hiện KHÔNG dùng `--st-shadow-glow` (ring hardcode 16% accent) — đã sửa citation này theo B3-A.
7. Coder xác minh lại vị trí `<style id="st-dynamic-theme">` trong `www/desk.html` tại HEAD làm việc (plan/thẩm định ghi `:109` — chưa đối chiếu ở lượt plan này) và ghi vào báo cáo.
7. **Login tách bạch:** `sanpra_uiv16.css:1430-1438` và dark `:1517-1518` (`.for-login … .form-control:focus`) — Phase 0 chỉ đọc và xác nhận rule login không phụ thuộc `--st-shadow-glow` theo cách bị đổi nghĩa; **không sửa login trong phase này** (nếu có phụ thuộc thì dừng và báo cáo, không tự lan phạm vi).

### 2.2 — Pill purple/gray theo token sẵn có (giữ trần 253 token)

Hiện trạng `sanpra_uiv16.css:1228-1230`:
`.indicator-pill.purple { background: rgba(139,92,246,.12); color: var(--sanpra-c-7c3aed) }` và `.gray/.grey` dùng `rgba(107,114,128,.1)` + `var(--sanpra-c-4b5563)`.
Token đã có: `--sanpra-c-7c3aed` (`sanpra_uiv16.css:30`), `--sanpra-c-6b7280` (`:12`), `--sanpra-c-4b5563` (`:98`).

1. `polish.css` :root ( cạnh các ink token hiện có ~`:24-28`): thêm
   `--st-purple-ink: color-mix(in srgb, var(--sanpra-c-7c3aed) X%, black);`
   `--st-gray-ink: color-mix(in srgb, var(--sanpra-c-4b5563) Y%, black);`
   với X/Y do coder tính để đạt contrast ≥ 4.5:1 (xem 2.3). Không hex literal.
2. `dark_mode.css` (cạnh ink dark hiện có `:125-129`): thêm `--st-purple-ink`/`--st-gray-ink` biến thể dark bằng `color-mix(… Z%, white)`, Z tính đạt ≥ 4.5:1 trên nền card dark `#1A1D27`. **Không đụng** 4 ink chính đã có (`dark_mode.css:125-129`).
3. `sanpra_uiv16.css:1228-1230`: đổi nền thành `color-mix(in srgb, var(--sanpra-c-7c3aed) 14%, transparent) !important` (purple) và `color-mix(in srgb, var(--sanpra-c-6b7280) 14%, transparent) !important` (gray/grey); màu chữ `var(--st-purple-ink)` / `var(--st-gray-ink)`. **Giữ nguyên cặp hai-token của gray như hiện trạng** (nền theo `--sanpra-c-6b7280`, mực theo `--sanpra-c-4b5563` — B3-B: không “đơn giản hoá” về một token vì làm lệch tương phản/hiển thị); chỉ đổi cơ chế sang color-mix + ink token. Giữ nguyên các pill còn lại ở `sanpra_uiv16.css:1203-1215` và bản runtime trong `theme_engine.py` (đã đúng từ PR #65 — không làm lại).

### 2.3 — Test contrast mở rộng (`tests/test_theme_contrast.py`)

Dùng `engine.contrast_ratio()` sẵn có (nhận 2 mã hex). Thêm test tính contrast cho **cả 6 màu pill** (success/error/warning/info có sẵn + purple/gray mới) ở light và dark, ngưỡng ≥ 4.5:1, với công thức nền **hiệu dụng** chốt cứng (B3-A): nền pill = hợp màu của tint trên card — kênh = `0.14*tint + 0.86*card` (light card `#FFFFFF`, dark card `#1A1D27`); mực ink = kết quả `color-mix` đúng như khai báo CSS (light: `p%*base + (1-p%)*black`; dark: `p%*base + (1-p%)*white`) rồi mới đổi sang hex để gọi `contrast_ratio(ink_hex, nền_hiệu_dụng_hex)`. Không so ink trực tiếp với card trắng/tối thuần. Test tự tính các màu hiệu dụng này bằng helper trộn kênh trong test; báo cáo coder phải trích số contrast in ra từ test cho từng cặp (B3-B).

### 2.4 — Bump version + pin test

- `sanpra_uiv16/hooks.py`: `sanpra_uiv16.css?v=87` → `?v=88`; `polish.css?v=6` → `?v=7`; `dark_mode.css?v=18` → `?v=19`.
- Kết quả grep đã xác minh ở B3 (cả 2 auditor): pin `polish.css?v=6` chỉ bị ghim ở `tests/test_polish_status_list.py` và `tests/test_migrate_edusuccess_css.py` — cập nhật đúng 2 file này; **không có** test nào ghim `sanpra_uiv16.css?v=` hay `dark_mode.css?v=` nên không tìm thêm. Coder vẫn grep lại `?v=` trong `tests/` trước khi sửa để chốt.
- **Không bump** `__init__.__version__`/`hooks.app_version` (đang `2.6.1`) trong Phase 0 — quyết định có chủ đích (B3-A), chỉ bump cache-buster asset.

## 3. Ngoài phạm vi (không làm ở Phase 0)

- Phase 1 (selected-row runtime đã có ở `theme_engine.py:1204-1205` — chỉ rà soát, không mở rộng), Phase 2 (breadcrumb/page-head), Phase 3 (workspace KPI).
- Không copy `.lt-*`, không thẻ hôm-nay đỏ, không màu loại GV, không lưới 7 cột.
- Không sửa 2 file Lịch trống ở ERP; không thêm token `--sanpra-c-*` mới; không dùng `--edu-*` mới cho component mới (chỉ giữ nguyên các dòng `--edu-*` không thuộc 2.1.5).

## 4. Acceptance

- TDD fail-before: test mới (contrast 6 pill + focus token guards) đỏ trên code hiện tại, xanh sau sửa; mutation (hoàn một trong các rule focus về màu cũ / đổi % mix về 100%) làm test đỏ thật.
- `pytest tests -q`: fail count **đúng 11** và đúng 11 tên test ở §1 (không tăng/giảm thầm lặng); `test_hex_tokens` xanh với đúng 253 token.
- `node --test` 4 file tường minh: 24/24 như baseline.
- Số contrast đo được của 6 pill (light/dark) ghi vào báo cáo coder; mọi mục chưa chạy ghi `CHƯA CHẠY`.

## 5. Rollback

Revert PR Phase 0 ở Sanpra + ERP bump pin ngược về `a2dbbf59`. Không có dữ liệu nghiệp vụ nào bị chạm.

## 6. Sau Phase 0 (erp slice riêng)

Bump `SANPRA_UI_GIT_COMMIT` ở `ops/versions.env` + `ops/compose/compose.core.yml` (+ mặc định `ARG` trong `apps/bench/Dockerfile` cho đồng nhất), deploy staging dưới khoá `ENV-STAGING`, probe computed style + screenshot light/dark; pixel không có phiên đăng nhập thì ghi `CHƯA CHẠY` kèm lý do.
