# PLAN_THEME_P3_20261229 — Phase 3: Workspace KPI nhịp label → số → meta

> **Ngày:** 2026-12-29 · **Repo:** `vietdungiitb/SanpraThemev16` · **Nhánh:** `feat/theme-p3-workspace-kpi-20261229`
> **Measured-at SHA:** Sanpra `3dde508c55ae8f9988983cdb31c551857ae28597` (`origin/vietnam-clean`, PR #69 Phase 2); ERP pin khớp SHA này
> **Cơ sở:** `PM-SB-174` + `THM-AUD-05` thứ tự phase (Phase 3 = Workspace KPI, rủi ro EditorJS cao nhất nên làm cuối)
> **Đã đọc lessons:** README, 02, 22, 61, 93, 99 (ERP repo)

## 1. DOM thật đã đo (container staging v16.64.1, 29/12/2026)

- Workspace number card (classic): `frappe/widgets/number_card_widget.js` — widget mang class `number-widget-box`; `set_title()` dựng head chứa label; body render `<div class="widget-content"><div class="number" style="color:…">…</div></div>` (`:329-331`, màu inline chỉ khi card có `color`); thống kê % thêm caret + caption với class `green-stat`/`red-stat`/`grey-stat` (`:354-365`).
- Island mode (`draw_number`, không phải classic) render đường riêng — CSS của phase này nhắm classic selectors đang dùng trên workspace hiện tại; island không bị đụng.
- Trang Number Card độc lập: `.number-card .number-card-head` (gradient, `sanpra_uiv16.css:1179-1184`), `.number-card-body .count/.number` 2rem accent (`:1185-1191`), `.number-card-number` tabular ở polish.
- Ràng buộc sẵn có phải giữ nguyên:
  - Loại trừ `.cdx-block` khi style `.widget` (`polish.css:110-114`) — mọi rule mới chỉ nhắm `.widget.number-widget-box` / `.number-card`, không nhắm `.widget` trần.
  - Core tự stretch các ce-block trong cùng hàng; override `align-items`/`height` làm hỏng stretch/SVG chart (`polish.css:1085-1089`) — **cấm** mọi khai báo height/align/flex cho khối workspace trong phase này.
  - Hover lift hiện có (`polish.css:122-127` gồm `.widget.number-widget-box:hover` translateY) — audit F10 ghi nhận gây nhảy hình khi quét chuột.

## 2. Phạm vi Phase 3 (chỉ `polish.css` + test + bump version)

Thêm section mới cuối `polish.css` "PHASE 3 — WORKSPACE KPI RHYTHM" với **chỉ thuộc tính typography/màu**, không layout:

1. Nhãn (head của widget): `#editorjs.desk-page .widget.number-widget-box .widget-head` — kiểm tra selector head thật trong base_widget trước khi chốt (coder grep `set_title` trong container/`base_widget.js` và ghi vào báo cáo; nếu head không có class `widget-head` thì dùng đúng class đo được, không đoán).
   Thuộc tính: `color: var(--st-text-muted); font-size: 0.8125rem; font-weight: 600; letter-spacing: 0.04em;` — không uppercase (nhãn tiếng Việt giữ nguyên dạng hiển thị), không đổi layout.
2. Số: `#editorjs.desk-page .widget.number-widget-box .widget-content .number` — `font-size: 1.75rem; font-weight: 700; line-height: 1.15; font-variant-numeric: tabular-nums;` (tabular đã có ở `polish.css:1091-1093`, bổ sung cỡ/đậm để nhịp label→số rõ như KPI card trang Lịch trống). Không đặt `color` (giữ màu inline theo từng card của core; chỉ khi không có inline thì kế thừa mặc định — không phát minh màu số mới).
3. Meta/stats: `.widget.number-widget-box .green-stat { color: var(--st-success-ink); }`, tương tự red→`var(--st-error-ink)`, grey→`var(--st-text-muted)` (token ink đã có từ Phase 0, dark đã có biến thể ở `dark_mode.css`). Không đổi caret/icon.
4. Trang Number Card độc lập: chỉ bổ sung nhịp cho `.number-card .number-card-body` — `font-variant-numeric: tabular-nums` cho `.count/.number` nếu chưa có ở main (đã có 2rem/700/accent ở `sanpra_uiv16.css:1185-1191`, không đổi các giá trị đó); phần tử mô tả/phụ (nếu core render `small`/caption trong body) đặt `color: var(--st-text-muted)` bằng selector đã đo, không đoán class.
5. Hover: `#editorjs.desk-page .widget.number-widget-box:hover { transform: none; }` (B3-A/B: selector **phải** scope `#editorjs.desk-page` tường minh như §2.1 để không rò ra bề mặt khác; specificity (1,2,1) thắng rule lift hiện có ở `polish.css:122-127`) — giữ shadow/border hover hiện có, chỉ tắt translateY gây nhảy hình (audit F10).
6. Guard tràn số (B3-B): trên `.number` thêm `min-width: 0; overflow-wrap: anywhere;` để số dài ở cột hẹp không tràn/đẩy layout (không đụng height/align của khối workspace).
7. Island mode: coder grep `draw_number`/`base_widget.js` xác minh island có mang class `number-widget-box` hay không, ghi bằng chứng (file:line) vào báo cáo; nếu island cũng mang class này thì rule typography áp cả island là chấp nhận được (chỉ cỡ chữ/màu), nếu không thì ghi rủi ro còn lại. Không viết rule riêng cho island trong phase này.
8. Mọi rule mới scoped trong `#editorjs.desk-page` hoặc `.widget.number-widget-box` để không rò ra bề mặt khác; chỉ dùng token `--st-*` (không `--edu-*` mới, không hex literal mới).

## 3. Test (TDD fail-before)

Mới `tests/test_theme_p3_workspace_kpi.py`:
- Presence guards đúng chuỗi rule của §2 (selector + thuộc tính token), gồm cả việc **không** có `height`/`align-items`/`transform: translateY` trong section Phase 3 (ngoại trừ `transform: none` ở mục 5) và không có `var(--edu-` trong section.
- Xoá rule chết hồi quy: assert `dark_mode.css`/`sanpra_uiv16.css` không đổi ngoài bump (qua diff khi review, không cần test).
- Cập nhật pin `polish.css?v=` trong mọi test đang ghim — đã xác minh gồm `tests/test_migrate_edusuccess_css.py` (kể cả docstring đầu file đang nhắc v=8), `tests/test_polish_status_list.py`, `tests/test_theme_p1_list_chip.py` và `tests/test_theme_p0_focus_pill.py`; coder grep lại `?v=` trong `tests/` trước khi sửa để chốt không sót (B3-B).

## 4. Bump version

Chỉ `polish.css` đổi → bump `?v=9` → `?v=10` trong `hooks.py` + cập nhật test pin liên quan.

## 5. Ngoài phạm vi

- Không sửa layout/stretch EditorJS, không đụng island mode, không copy `.lt-*`, không sửa 2 file Lịch trống ở ERP.
- Smart Home (`smart_home.css`) không đổi trong phase này (đã có hệ riêng; chỉ ghi nhận nếu xung đột selector được phát hiện).

## 6. Acceptance

- Test mới đỏ trước → xanh sau; mutation xoá 1 rule nhịp (vd font-size số) làm test đỏ.
- Full pytest: không tăng fail so baseline tại `3dde508c` (đúng 11 fail cũ); node 24/24; `test_hex_tokens` xanh (không token mới, không hex mới).
- Báo cáo coder phải kèm: selector head đã đo bằng chứng (file:line), kết luận island có mang `number-widget-box` hay không, và số contrast nếu có cặp nào phải sửa màu ở §2.2.
- Bump pin ERP + UAT staging: hooks chứa `polish.css?v=10`, container/HTTP asset đúng; pixel/computed-style light+dark ghi `CHƯA CHẠY` nếu không có phiên đăng nhập (đặc biệt cần eyeball: card không vỡ stretch, không nhảy hover).

## 7. Rollback

Revert PR Sanpra + bump pin ERP ngược về `3dde508c`.
