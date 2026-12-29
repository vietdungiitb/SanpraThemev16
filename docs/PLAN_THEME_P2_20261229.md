# PLAN_THEME_P2_20261229 — Phase 2: Page-head/Breadcrumb AA + section title

> **Ngày:** 2026-12-29 · **Repo:** `vietdungiitb/SanpraThemev16` · **Nhánh:** `feat/theme-p2-pagehead-20261229`
> **Measured-at SHA:** Sanpra `08a5abbfcc821b18112a98fa640c9e15075fb9ae` (`origin/vietnam-clean`, PR #68 Phase 1); ERP pin khớp SHA này
> **Cơ sở:** `PM-SB-174`, `THM-AUD-05` thứ tự phase; audit gốc §6 P4 (nay là Phase 2 theo thứ tự mới)
> **Đã đọc lessons:** README, 02, 22, 61, 93, 99 (ERP repo)

## 1. Hiện trạng đã đo tại SHA trên (cascade phân tích tĩnh)

Thứ tự nạp (`hooks.py`): `sanpra_uiv16.css?v=88` → … → `polish.css?v=8` → `dark_mode.css?v=19`; CSS động `st-dynamic-theme` chèn sau tất cả (`www/desk.html:109`).

- **Nền page-head dark** có 3 rule `!important` cạnh tranh:
  1. `sanpra_uiv16.css:1159-1168` gradient `--st-dark → --st-dark-mid`, specificity (0,3,1);
  2. `dark_mode.css:196-199` `background-color: var(--st-card-bg)` (0,2,1) — thua (1) về specificity;
  3. `dark_mode.css:209-212` gradient `--st-card-bg → --st-input-bg`, specificity (0,3,1) bằng (1) nhưng nạp sau → **thắng**. Nền hiệu dụng = gradient `#1a1d27 → #252836`.
- **Breadcrumb dark**: container nhận `rgba(255,255,255,0.65)` từ `sanpra_uiv16.css:1173-1176` (0,3,1); phần tử `span`/`a` con bị `dark_mode.css:203-204` đặt `var(--st-text)` (#e2e8f0, :417) specificity (0,3,1) nạp sau → thắng trên span/a. Văn bản trực tiếp trong container (dấu phân cách) vẫn theo .65.
- **Breadcrumb light**: `sanpra_uiv16.css:1140-1145` đặt container `var(--st-text-muted)` = `#6b7280` (`:344`) trên nền page-head trắng (`#ffffff`, `:1123`).
- **Page title**: light `--st-text` #1a1a2e trên trắng (tương phản cao); dark `--st-text` #e2e8f0 (dark_mode :201-206) trên gradient hiệu dụng.
- Ước tính tĩnh ban đầu (coder phải tính lại bằng test): muted #6b7280/trắng ≈ 4.8:1 (đạt, sát ngưỡng); dark text/container đều trên nền tối — dự kiến đạt. Kết luận AA phải bằng số đo trong test (mục 2.1), không bằng ước tính này.
- Sticky tabs (`sanpra_uiv16.css:963-981`) dùng `--st-header-height/--page-head-height` — Phase 2 không đụng layout này.

## 2. Phạm vi Phase 2

### 2.1 — Test contrast breadcrumb/page-head (analytic, TDD)

Thêm vào `tests/test_theme_contrast.py` (dùng `engine.contrast_ratio` + helper blend kênh như P0):
- Light: `--st-text-muted` #6b7280 trên `#FFFFFF` ≥ 4.5.
- Dark: `--st-text` #e2e8f0 trên **cả hai đầu gradient hiệu dụng** (`#1a1d27` và `#252836`) ≥ 4.5.
- Dark container: màu hiệu dụng của `rgba(255,255,255,0.65)` trên từng đầu gradient (blend alpha) so với chính đầu gradient đó ≥ 4.5.
- Page title light #1a1a2e/trắng và dark #e2e8f0 trên hai đầu gradient ≥ 4.5 (khóa hồi quy).
Test đọc giá trị token từ đúng khai báo hiện tại trong CSS (không hardcode lại số lệch khai báo) — nếu token đổi thì test tự cập nhật theo; mutation: đổi muted về màu nhạt hơn ngưỡng phải đỏ.

### 2.2 — Chỉ sửa khi test đỏ

- Nếu mọi cặp đạt ≥ 4.5: **không sửa rule page-head/breadcrumb nào** (tránh sửa thừa phá cascade đã ổn) — Phase 2 chỉ thêm test + section-title.
- Nếu cặp nào < 4.5: sửa tối thiểu đúng rule đó bằng token sẵn có (ưu tiên đổi giá trị áp dụng: container dark .65 → token `--st-text` hoặc nâng alpha lên mức đạt; light muted → token đậm hơn đã có như `--sanpra-c-475569` nếu tồn tại trong :root) + ghi số trước/sau vào báo cáo. Không thêm token `--sanpra-c-*` mới.

### 2.3 — `.st-section-title` (component mới, unused-by-design)

Thêm vào `polish.css` (section Phase 2 mới cuối file):
`.st-section-title { border-left: 4px solid var(--st-accent); padding-left: 10px; font-weight: 700; color: var(--st-text); letter-spacing: 0.04em; }`
- Chỉ token `--st-*`; không màu cứng, không copy `.lt-panel h2` (đỏ cứng) — học nhịp viền-trái từ trang Lịch trống, màu theo accent runtime.
- Chưa gắn vào bề mặt nào (giống `.st-filter-chip` ở P1) — ghi rõ unused-by-design trong comment + báo cáo; không kỳ vọng UAT hiển thị.

### 2.4 — Bump version

- Chỉ sửa `polish.css` (+ có thể `dark_mode.css`/`sanpra_uiv16.css` nếu 2.2 bắt buộc): bump đúng file chạm tới (`polish ?v=8→9`, và tương ứng nếu có), cập nhật mọi test ghim `?v=` liên quan (grep lại trước khi sửa).

## 3. Ngoài phạm vi

- Không sửa layout page-head/sticky tabs/padding; không đổi token giá trị nếu test đã đạt.
- Không copy `.lt-*`; không đụng 2 file Lịch trống ở ERP.
- Probe computed-style bằng trình duyệt: **CHƯA CHẠY** ở phase này nếu không có phiên đăng nhập — phân tích cascade tĩnh + contrast math là bằng chứng thay thế, ghi rõ trong báo cáo/UAT.

## 4. Acceptance

- TDD: test contrast mới đỏ khi cố ý làm nhạt một cặp màu (mutation đã chạy thử), xanh sau khi chốt.
- Full pytest không tăng fail so baseline tại `08a5abb` (341 passed / đúng 11 fail cũ); node 24/24; `test_hex_tokens` xanh.
- Bump pin ERP + UAT staging: hooks chứa bản `?v=` mới, container/HTTP asset đúng; pixel/computed-style ghi `CHƯA CHẠY` kèm lý do nếu không có phiên đăng nhập.

## 5. Rollback

Revert PR Sanpra + bump pin ERP ngược về `08a5abbf`.
