// Kiểm tra giao diện tự động (buổi 10): mở dashboard bằng Chromium, đi hết 9 tab + trang đổi dữ liệu + /docs, bấm các thao tác chính
// (lọc EDA, dự đoán kèm mã sản phẩm, câu tiếng Việt, lọc rủi ro Cao + mở chi tiết, chủ đề, dự báo từng sản phẩm, trợ lý AI, tải PDF + 6 CSV).
// Ghi lại lỗi console, lỗi trang, phản hồi HTTP ≥ 400 và chữ báo lỗi hiện trên giao diện.
//   npm i -g playwright && npx playwright install chromium        # một lần
//   NODE_PATH=$(npm root -g) node scripts/ui_check.js http://localhost:8000
// Kết quả mong đợi: mọi bước "ok"; vấn đề duy nhất là HTTP 422 của câu tiếng Việt (mô hình chỉ học tiếng Anh – có thông báo rõ).
const { chromium } = require('playwright');
const BASE = process.argv[2] || 'http://localhost:8000';
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
(async () => {
  const b = await chromium.launch(); const ctx = await b.newContext({ viewport: { width: 1366, height: 768 }, acceptDownloads: true });
  const p = await ctx.newPage(); const issues = []; const done = [];
  p.on('console', (m) => { if (m.type() === 'error' || m.type() === 'warning') issues.push(`console.${m.type()}: ${m.text().slice(0, 200)}`); });
  p.on('pageerror', (e) => issues.push('pageerror: ' + e.message.slice(0, 200)));
  p.on('response', (r) => { if (r.status() >= 400) issues.push(`HTTP ${r.status()} ${r.request().method()} ${r.url().replace(BASE, '')}`); });
  const step = async (name, fn) => { try { await fn(); done.push('ok  ' + name); } catch (e) { issues.push(`STEP ${name}: ${e.message.split('\n')[0].slice(0, 160)}`); done.push('ERR ' + name); } };
  const tab = async (n) => { await p.getByRole('button', { name: n, exact: true }).first().click(); await sleep(2500); };
  const errText = async (n) => { const t = await p.locator('body').innerText(); const m = t.match(/(Không tải được|Đã xảy ra lỗi|Lỗi máy chủ|undefined|NaN)/); if (m) issues.push(`TEXT ${n}: "${m[0]}"`); };
  await step('mở trang', async () => { await p.goto(BASE); await p.getByText('Chỉ số hài lòng khách hàng').first().waitFor({ timeout: 90000 }); await sleep(2500); await errText('Tổng quan'); });
  for (const t of ['Phân tích (EDA)', 'Mô hình ML', 'Tự nhập dự đoán', 'Sản phẩm & cảnh báo', 'Chủ đề phàn nàn', 'Dự báo', 'Trợ lý AI', 'Báo cáo', 'Tổng quan']) {
    await step('tab ' + t, async () => { await tab(t); await p.evaluate(() => window.scrollTo(0, document.body.scrollHeight)); await sleep(800); await errText(t); });
  }
  await step('EDA lọc Tiêu cực + 2011', async () => { await tab('Phân tích (EDA)'); const s = p.locator('label', { hasText: 'Cảm xúc' }).locator('select'); await s.selectOption({ index: 1 }); await p.getByRole('button', { name: /Áp dụng/ }).click(); await sleep(3000); await errText('EDA lọc'); await p.getByRole('button', { name: /Bỏ lọc/ }).click(); await sleep(1000); });
  await step('dự đoán + mã sản phẩm', async () => { await tab('Tự nhập dự đoán'); await p.locator('textarea').fill('The coffee arrived stale and the box was crushed. Very disappointed.'); const top = await (await p.request.get(BASE + '/api/products?risk=high&page_size=5')).json(); await p.getByPlaceholder('VD: B007JFMH8M').fill(top.items[0]?.product_id || ''); await p.locator('button.btn-primary').first().click(); await sleep(2500); await errText('dự đoán'); });
  await step('dự đoán câu tiếng Việt → thông báo rõ', async () => { await p.getByPlaceholder('VD: B007JFMH8M').fill(''); await p.locator('textarea').fill('Cà phê này rất ngon và giao hàng nhanh, tôi sẽ mua lại'); await p.locator('button.btn-primary').first().click(); await sleep(2000); });
  await step('sản phẩm: lọc Cao, mở chi tiết', async () => { await tab('Sản phẩm & cảnh báo'); await p.locator('button', { hasText: 'Cao' }).first().click(); await sleep(2000); await p.locator('table tbody tr').first().click(); await sleep(3500); await errText('ngăn chi tiết'); await p.keyboard.press('Escape'); await sleep(800); });
  await step('chủ đề: mở một chủ đề', async () => { await tab('Chủ đề phàn nàn'); const c = p.locator('button, [role=button]').filter({ hasText: /đánh giá/ }).nth(1); if (await c.count()) { await c.click(); await sleep(2000); } await errText('chủ đề'); });
  await step('dự báo: từng sản phẩm', async () => { await tab('Dự báo'); await p.getByRole('radio', { name: 'Từng sản phẩm' }).click(); await sleep(1500); const ch = p.locator('button.chip').first(); if (await ch.count()) { await ch.click(); await sleep(3000); } await errText('dự báo sản phẩm'); });
  await step('trợ lý AI: phân tích + chatbot', async () => { await tab('Trợ lý AI'); const ch = p.locator('button.chip').first(); await ch.click(); await sleep(500); await p.getByRole('button', { name: 'Phân tích', exact: true }).click(); await sleep(4000); await errText('AI'); const q = p.getByText('Những sản phẩm nào đang rủi ro cao và vì sao?').first(); if (await q.count()) { await q.click(); await sleep(5000); } await errText('chatbot'); });
  await step('báo cáo: tải PDF + 6 CSV', async () => { await tab('Báo cáo'); const dl = p.waitForEvent('download', { timeout: 120000 }); await p.getByRole('button', { name: /Tạo và tải PDF/ }).click(); const d = await dl; const f = await d.path(); const fs = require('fs'); if (fs.statSync(f).size < 20000) issues.push('PDF quá nhỏ'); for (const t of ['product_risk', 'topics', 'predictions', 'monthly', 'forecast', 'model_metrics']) { const r = await p.request.get(BASE + '/api/export/' + t); if (r.status() !== 200 || (await r.body()).length < 50) issues.push('CSV ' + t + ' ' + r.status()); } });
  await step('trang đổi dữ liệu', async () => { await p.getByRole('button', { name: /Đổi dữ liệu/ }).click(); await sleep(1500); await errText('đổi dữ liệu'); });
  await step('trang /docs', async () => { await p.goto(BASE + '/docs'); await p.getByText('FoodReview Insight API').first().waitFor({ timeout: 20000 }); });
  console.log(done.join('\n')); console.log('--- VẤN ĐỀ (' + issues.length + ')'); console.log(issues.join('\n'));
  await b.close();
})();
