# PLAN_THEME_P1_20261229 — Phase 1: List selected/focus row + filter chip density

> **Ngày:** 2026-12-29 · **Repo:** `vietdungiitb/SanpraThemev16` · **Nhánh:** `feat/theme-p1-list-chip-20261229`
> **Measured-at SHA:** Sanpra `17f918e0ebf28acc67bb7a768a8483aa312df887` (`origin/vietnam-clean`, PR #67 Phase 0) · ERP pin khớp SHA này
> **Cơ sở:** `PM-SB-174` + `THM-AUD-05` (thứ tự phase) · tiền lệ Phase 0 (`docs/PLAN_THEME_P0_20261229.md`)
> **Baseline đo tại SHA trên:** `pytest tests -q` → 332 passed / 11 failed sẵn (đúng 11 tên ở plan P0 §1); `node --test` 4 file tường minh → 24/24.

## 1. DOM thật đã đo (container staging v16.64.1, 29/12/2026)

- List view chuẩn: hàng là `.list-row-container` có `tabindex="1"` (nhận focus bàn phím), bên trong chứa `.list-row` (`.list-row-col`, `.list-row-checkbox`): `apps/frappe/frappe/public/js/frappe/list/list_view.js:1681-1682,1572-1573`.
- Trạng thái chọn: không có class `selected` trên row trong list view chuẩn — chọn qua checkbox (`.list-row-checkbox`, `list_view.js:1427`); DOM có thể suy ra trạng thái chọn bằng `:has(.list-row-checkbox:checked)`.
- Runtime của chính theme đã phát sẵn nền chọn/hover: `theme_engine.py:1204-1205` (`.list-row:hover/.dt-row:hover/.grid-row:hover` và `.list-row.list-row--selected,.dt-row--highlight,.grid-row.selected` dùng `--st-row-hover/--st-row-selected`). Phase 1 **không** viết lại runtime; chỉ bổ sung CSS tĩnh tương đương để hoạt động cả khi theme engine tắt/fallback, cộng trạng thái focus thật.
- Grep trong core tại `list_view.js` không có `list-row--selected`/`dt-row--highlight` — hai selector này là chuẩn của theme cho datatable/grid; mọi rule tĩnh phải dual-pattern và giữ token `--st-row-selected` do engine phát (fallback `var(--st-row-selected, color-mix(in srgb, var(--st-accent) 12%, transparent))` khi engine tắt).

## 2. Phạm vi Phase 1

### 2.1 — Selected/focus row trong `polish.css` (section mới cuối khối list đã migrate, hoặc section mới "PHASE 1")

1. Nền chọn tĩnh (**chỉ là fallback khi theme_engine tắt/không phát runtime** — B3-A: khi engine chạy, rule runtime ở `theme_engine.py:1205` thắng do nạp sau; rule tĩnh phải khớp token/fallback y hệt để không drift): `.list-row.list-row--selected, .dt-row--highlight, .grid-row.selected { background-color: var(--st-row-selected, color-mix(in srgb, var(--st-accent) 12%, transparent)) !important; }`.
2. Chọn bằng checkbox (list view chuẩn): `.list-row-container:has(.list-row-checkbox:checked) { background-color: var(--st-row-selected, color-mix(in srgb, var(--st-accent) 12%, transparent)) !important; }` — selector đã đo trên DOM thật: phần tử mang class `.list-row-checkbox` **chính là input** (`list_view.js:2841` dùng `.list-row-checkbox:checked`); **có `!important` có chủ đích** (B3-A): hover hiện có ở `sanpra_uiv16.css:982-985` cũng `!important`, không có `!important` thì màu chọn bị hover nuốt mất.
3. Focus bàn phím — **một cơ chế duy nhất là `box-shadow`** (B3-A: tránh cộng dồn với ring toàn cục `:focus-visible` ở `polish.css:154-159` vốn đặt `outline:none` + shadow): `.list-row-container:focus-visible { box-shadow: inset 0 0 0 var(--st-focus-width, 3px) color-mix(in srgb, var(--st-focus, var(--st-accent)) 42%, transparent); }` — specificity `(0,2,0)` thắng rule toàn cục `(0,1,0)` nên shadow của container là shadow duy nhất; **bỏ** rule `:focus-within` inset riêng đã dự kiến trước đó. Không đổi layout/padding.
4. Dark mode: không thêm token mới; các rule trên dùng token runtime đã có biến thể theo `html[data-theme="dark"]` ở engine (`theme_engine.py:1123-1124`). Coder kiểm tra rule tĩnh không ghi đè dark bằng màu cứng (chỉ dùng `var(--st-*)`).

### 2.2 — `.st-filter-chip` dùng chung (học pattern `.lt-chip`, không copy class)

Thêm vào `polish.css` (ngay sau section list hiện có hoặc section Phase 1 mới):
- `.st-filter-chip`: pill `border-radius:999px`, `border:1px solid var(--st-border)`, `background: var(--st-card-bg)`, chữ `var(--st-text)`, padding theo nhịp hiện có của theme (tham chiếu `.lt-chip` chỉ để lấy nhịp, không bê nguyên số nếu lệch hệ radii — dùng token `--st-radius-pill` sẵn có nếu tồn tại).
- `.st-filter-chip.active`: nền `var(--st-accent)`, chữ `var(--st-btn-primary-text, var(--sanpra-c-fff))` — **token-only, không hex literal** (B3-B: pattern fallback này đã có thật ở `sanpra_uiv16.css:1150`).
- Hover/focus-visible dùng `--st-focus` như hệ Phase 0.
- Component này hiện chưa có nơi dùng trong Desk (chỉ chuẩn bị sẵn cho các page/list dùng sau) — **unused-by-design** (B3-A): presence-only là đủ, không kỳ vọng hiển thị/UAT pixel ở Phase 1; ghi rõ trong báo cáo để không ai tưởng đã gắn vào bề mặt nào.

### 2.3 — Test (TDD fail-before)

Mới `tests/test_theme_p1_list_chip.py`:
- Presence guards đúng chuỗi rule của 2.1/2.2 (selector + `var(--st-row-selected` + `var(--st-focus` + `.st-filter-chip`).
- Guard phủ định: không hex literal mới ngoài token block (đã có `test_hex_tokens` bao toàn cục — chỉ cần xanh), không `var(--edu-` trong section Phase 1.
- Mutation tự kiểm: xoá 1 rule selected → test đỏ (ghi vào báo cáo).
- Cập nhật pin `polish.css?v=` trong test ghim hiện có sau khi bump.

### 2.4 — Bump version

Chỉ sửa `polish.css` → bump `polish.css?v=7` → `?v=8` trong `hooks.py` + cập nhật 2 test ghim (`test_polish_status_list.py`, `test_migrate_edusuccess_css.py`). Không đụng `sanpra_uiv16.css`/`dark_mode.css` ở phase này (nếu bắt buộc thì bump tương ứng + nêu lý do).

## 3. Ngoài phạm vi

- Không sửa `theme_engine.py` (runtime đã phát selected/hover).
- Không đổi density layout của filter-bar hiện có (đã polish ở các phase trước); `.st-filter-chip` là component mới, chưa gắn vào bề mặt nào.
- Không copy `.lt-*`, không card hôm-nay đỏ, không màu loại GV.

## 4. Acceptance

- Test mới đỏ trước → xanh sau; `test_hex_tokens` xanh (không thêm hex literal ngoài token block — không diễn đạt theo số đếm token); full pytest không tăng fail so baseline (đúng 11 tên cũ); node 24/24.
- Bump pin ở ERP (versions.env + compose + Dockerfile) và UAT staging: hooks chứa `polish.css?v=8`, container/HTTP asset đúng nội dung; pixel/computed-style light+dark ghi `CHƯA CHẠY` nếu không có phiên đăng nhập.

## 5. Rollback

Revert PR Sanpra + bump pin ERP ngược về `17f918e0`.
