// Đo tự động luồng NFR-06 “tải file → tổng quan → dự đoán” như một người dùng mới (chỉ bấm nút nhìn thấy trên giao diện, không gọi API):
// ghi thời điểm từng bước, số thao tác, chụp 3 ảnh màn hình. Không thay được thử nghiệm với người dùng thật – chỉ đo thời gian và số thao tác tối thiểu.
//   NODE_PATH=$(npm root -g) node scripts/nfr06_flow.js http://localhost:8000 duong/dan/file.csv thu_muc_anh
const { chromium } = require('playwright');
const [BASE, FILE, OUT] = [process.argv[2], process.argv[3], process.argv[4] || '.'];
(async () => {
  const b = await chromium.launch();
  const p = await (await b.newContext({ viewport: { width: 1366, height: 768 }, deviceScaleFactor: 1 })).newPage();
  const errs = []; p.on('pageerror', (e) => errs.push(e.message)); p.on('response', (r) => { if (r.status() >= 500) errs.push(`HTTP ${r.status()} ${r.url()}`); });
  const t0 = Date.now(); const log = []; let actions = 0;
  const mark = (s) => { const t = ((Date.now() - t0) / 1000).toFixed(1); log.push(`${t.padStart(6)} s  ${s}`); console.log(`${t.padStart(6)} s  ${s}`); };
  await p.goto(BASE); await p.getByText('Tải file đánh giá thực phẩm').first().waitFor({ timeout: 60000 }); mark('Mở trang đầu (màn hình tải dữ liệu)');
  // Thao tác 1: bấm vùng chọn file, chọn file trong hộp thoại
  const [fc] = await Promise.all([p.waitForEvent('filechooser'), p.locator('[role=button]').filter({ has: p.locator('input[type=file]') }).first().click()]);
  actions++; await fc.setFiles(FILE); actions++; mark(`Chọn file ${FILE.split('/').pop()} (2 thao tác: bấm vùng chọn file, chọn file)`);
  await p.getByText(/Đang tải file lên|Đang xử lý dữ liệu/).first().waitFor({ timeout: 60000 }); mark('Hệ thống bắt đầu tải lên và xử lý');
  await p.getByText('Đã xử lý xong').first().waitFor({ timeout: 900000 }); mark('Xử lý xong 7 bước (làm sạch, mô hình, chủ đề, dự báo, cảnh báo)');
  await p.screenshot({ path: `${OUT}/nfr06_1_xu_ly_xong.png` });
  await p.getByRole('button', { name: 'Mở dashboard' }).click(); actions++;
  await p.getByText('Chỉ số hài lòng khách hàng').first().waitFor({ timeout: 60000 }); mark('Mở dashboard – tab Tổng quan hiện chỉ số hài lòng');
  await p.waitForTimeout(1500); await p.screenshot({ path: `${OUT}/nfr06_2_tong_quan.png` });
  await p.getByRole('button', { name: 'Tự nhập dự đoán', exact: true }).first().click(); actions++; mark('Mở tab Tự nhập dự đoán');
  await p.locator('textarea').fill('The coffee arrived stale and the box was crushed. Very disappointed, I will not buy again.'); actions++;
  await p.locator('button.btn-primary').first().click(); actions++;
  await p.getByText(/Tiêu cực|Tích cực|Trung lập/).first().waitFor({ timeout: 60000 }); await p.waitForTimeout(800);
  const body = await p.locator('main').innerText().catch(() => p.locator('body').innerText());
  const m = body.match(/(Tiêu cực|Tích cực|Trung lập)[^\n]{0,60}/); mark(`Có kết quả dự đoán: ${m ? m[0] : '?'}`);
  await p.screenshot({ path: `${OUT}/nfr06_3_du_doan.png` });
  const total = (Date.now() - t0) / 1000;
  console.log(`TONG_GIAY=${total.toFixed(1)}; THAO_TAC=${actions}; LOI=${errs.length}`); if (errs.length) console.log(errs.join('\n'));
  await b.close();
})();
