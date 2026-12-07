/**
 * Fail-before test cho bug: workspace có is_hidden vẫn hiện ở Icon Rail và
 * All Options panel.
 *
 * Chạy: node --test tests/hidden_workspaces.test.js
 *
 * Test cắt đúng thân function của bộ lọc ra khỏi file JS THẬT rồi chạy trong
 * node:vm (không grep chuỗi suông), và kiểm cả 2 call-site có dùng nó.
 * Chạy cho mọi bản JS có logic này (file chính + bản mirror nếu có).
 */
const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const test = require("node:test");
const vm = require("node:vm");

const ROOT = path.join(__dirname, "..");
const JS_DIR = path.join(ROOT, "sanpra_uiv16", "public", "js");
const JS_FILES = ["sanpra_uiv16.js", "sanpra_uiv16_v2.js"]
	.map((name) => path.join(JS_DIR, name))
	.filter((file) => fs.existsSync(file));

const PAGES = [
	{ name: "Visible", title: "Visible", is_hidden: 0 },
	{ name: "Hidden", title: "Hidden", is_hidden: 1 },
	{ name: "Visible Child", title: "Visible Child", parent_page: "Visible" },
	{ name: "Hidden Child", title: "Hidden Child", parent_page: "Visible", is_hidden: 1 },
];

function source(file) {
	return fs.readFileSync(file, "utf8");
}

function loadFilter(file) {
	const js = source(file);
	const start = js.indexOf("function visibleWorkspacePages");
	assert.notEqual(start, -1, `thiếu helper visibleWorkspacePages trong ${path.basename(file)}`);
	let depth = 0;
	let end = start;
	for (; end < js.length; end++) {
		if (js[end] === "{") depth++;
		else if (js[end] === "}" && --depth === 0) break;
	}
	const sandbox = {};
	vm.runInNewContext(
		js.slice(start, end + 1) + "\nthis.visibleWorkspacePages = visibleWorkspacePages;",
		sandbox,
	);
	return sandbox.visibleWorkspacePages;
}

for (const file of JS_FILES) {
	const label = path.basename(file);

	test(`${label}: page is_hidden bị loại khỏi danh sách Rail và Options`, () => {
		const visibleWorkspacePages = loadFilter(file);
		const names = Array.from(visibleWorkspacePages(PAGES), (p) => p.name);

		assert.deepEqual(names, ["Visible", "Visible Child"]);
	});

	test(`${label}: input sạch (không có is_hidden) giữ nguyên`, () => {
		const visibleWorkspacePages = loadFilter(file);
		const clean = PAGES.filter((p) => !p.is_hidden);

		assert.deepEqual(Array.from(visibleWorkspacePages(clean)), clean);
	});

	test(`${label}: cả Icon Rail lẫn All Options panel đều dùng bộ lọc`, () => {
		const js = source(file);

		assert.match(js, /var pages = visibleWorkspacePages\(message\.pages\)/);
		assert.match(js, /pages = visibleWorkspacePages\(pages\);/);
	});
}

test("có ít nhất một file JS để kiểm", () => {
	assert.ok(JS_FILES.length > 0);
});
