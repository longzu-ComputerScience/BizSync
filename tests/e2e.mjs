// Chạy trọn luồng trên trình duyệt thật. Tự bật máy chủ với dữ liệu tạm: node tests/e2e.mjs [thư mục ảnh]
import { spawn } from 'node:child_process'
import { mkdtempSync, readFileSync, rmSync } from 'node:fs'
import { tmpdir } from 'node:os'
import { join } from 'node:path'
import assert from 'node:assert/strict'
import { open, wait } from './browser.mjs'

const port = 8700 + Math.floor(Math.random() * 200), dir = mkdtempSync(join(tmpdir(), 'bizsync-e2e-')), shots = process.argv[2]
const srv = spawn(process.env.PYTHON || 'python', ['-m', 'bizsync'], { env: { ...process.env, PORT: port, BIZSYNC_VAR: dir, PYTHONUTF8: '1' }, stdio: 'ignore' })
const url = `http://127.0.0.1:${port}/`
for (let i = 0; i < 80; i++) { if (await fetch(url).then(r => r.ok).catch(() => false)) break; await wait(200) }
const b = await open(url)
const BT = 'IB2600249677-00', VB = 'IB2600594199-00', VH = 'IB2600617043-00'
const T = s => b.js(`return document.querySelector(${JSON.stringify(s)})?.textContent.trim()`), N = s => b.js(`return document.querySelectorAll(${JSON.stringify(s)}).length`)
const has = (sel, s) => b.until(`document.querySelector(${JSON.stringify(sel)})?.textContent.includes(${JSON.stringify(s)})`), toast = s => has('#toast', s)
const pass = n => b.until(`document.querySelectorAll('.stage .vr .st.pass').length===${n}&&document.querySelectorAll('.stage .vr').length===5`), ready = n => b.until(`document.querySelector('.answer .big b')?.textContent.trim()==='${n}'`)
const nav = async (h, sel) => { await b.js(`location.hash='${h}'`); await b.until(`location.hash==='#${h}'&&document.querySelector(${JSON.stringify(sel)})`) }
const pic = async (n, full) => { if (shots) { await wait(1700); await b.js(`document.querySelector('#toast').hidden=true`); await b.shot(join(shots, n + '.png'), full); await b.js(`document.querySelector('#toast').hidden=false`) } }
const ok = async fill => { await b.until(`document.querySelector('#dialog').open`); if (fill) await b.js(fill); await b.click('#dialog button[value="ok"]'); await b.until(`!document.querySelector('#dialog').open`) }
const set = (sel, v, ev = 'change') => b.js(`const e=document.querySelector(${JSON.stringify(sel)});if(!e)throw Error('Không thấy '+${JSON.stringify(sel)});e.value=${JSON.stringify(v)};e.dispatchEvent(new Event('${ev}',{bubbles:true}))`)
const saved = () => b.until(`document.querySelector('#saved')?.textContent==='Đã lưu và tính lại'`)
const field = async (f, v) => { await set(`[data-f="${f}"]`, v); await wait(60); await saved() }
const live = () => T('#side .opt-n b').then(Number)
const steps = []; const step = async (n, f) => { await f(); steps.push(n); console.log('đạt:', n) }
try {
  await step('Trang giới thiệu: bật quyết định, thử tình huống xấu', async () => {
    await b.until(`document.querySelector('.hero-n')`); const n = () => T('.hero-n')
    assert.equal(await n(), '2/5')
    await b.click('[data-bit="0"]'); assert.equal(await n(), '4/5'); await b.click('[data-bit="1"]'); assert.equal(await n(), '5/5'); await pic('00-gioi-thieu', true)
    await b.click('[data-bit="3"]'); assert.equal(await n(), '4/5'); await b.click('[data-bit="2"]'); assert.equal(await n(), '5/5')
  })
  await step('Phòng thử: gói Văn Hán còn vướng 3 trong 5 điều kiện', async () => { await b.click('[data-act="demo-go"]'); await has('.stage h1', 'Còn vướng 3 trong 5'); await pic('01-hien-trang') })
  await step('Bật liên danh và chứng từ thì đủ, có giá phải trả', async () => {
    await b.click('[data-lever="jv-x"]'); await has('.stage h1', 'Còn vướng 1'); await b.until(`document.querySelector('.ch.key [data-lever="doc-h2"]')`); await b.click('[data-lever="doc-h2"]'); await has('.stage h1', 'Đủ điều kiện nếu'); await pass(5)
    const sum = await T('.sum dl'); assert.match(sum, /33 triệu/); assert.match(sum, /10 ngày/); assert.match(sum, /18,5 tỷ/); await pic('02-thu', true); await pic('02-thu-man')
  })
  await step('Kéo tỷ lệ liên danh đổi kết quả', async () => { await set('[data-share="jv-x"]', 80); await has('.stage h1', 'Còn vướng'); await set('[data-share="jv-x"]', 60); await has('.stage h1', 'Đủ điều kiện nếu') })
  await step('Tình huống xấu làm hỏng tài chính, cam kết tín dụng cứu được', async () => {
    await b.click('[data-shock="liquid"]'); await has('.stage h1', 'Không còn đủ'); await pass(4); assert.ok(await N('.vr-t .mat')); await pic('03-tinh-huong')
    await b.click('.stage [data-shock=""]'); await pass(5); await b.click('[data-credit]'); await has('.shocks p', '6/7'); await b.click('[data-credit]'); await has('.shocks p', '4/7')
  })
  await step('Hạn đóng thầu gần hơn thì báo trễ', async () => { await set('[data-left]', 7); await b.until(`document.querySelector('.sum .late')`); assert.match(await T('.sum .late'), /không kịp hạn/); await set('[data-left]', 20); await b.until(`!document.querySelector('.sum .late')`) })
  await step('Sửa chi phí của một quyết định', async () => { await b.click('[data-edit="doc-h2"]'); await ok(`document.querySelector('#dialog [name=cost]').value='12'`); await has('.sum dl', '37 triệu') })
  await step('Tự đặt một quyết định rồi xoá', async () => {
    await b.click('[data-act="lever"]'); await ok(`document.querySelector('#dialog [name=amount]').value='3';document.querySelector('#dialog [name=cost]').value='20'`)
    await b.until(`document.querySelector('[data-lever^="them-"]:checked')`); await has('.sum dl', '57 triệu')
    await b.js(`document.querySelector('[data-edit^="them-"]').click()`); await ok(`document.querySelector('#dialog [name=drop]').checked=true`); await b.until(`!document.querySelector('[data-lever^="them-"]')`); await has('.sum dl', '37 triệu')
  })
  await step('Bấm một thanh mở căn cứ: phép tính, câu gốc, nguồn; đóng bằng Escape', async () => {
    await b.click('[data-crit-open="finance"]'); await b.until(`document.querySelector('#drawer mark')`); assert.equal(await T('#drawer mark'), '9.260.349.000'); assert.match(await T('#drawer'), /TNL 9,00 tỷ/)
    assert.ok(await b.js(`return [...document.querySelectorAll('#drawer a')].some(a=>/bidwinner/.test(a.href))`)); await pic('04-can-cu')
    await b.key('Tab'); assert.ok(await b.js(`return document.querySelector('#drawer').contains(document.activeElement)`)); await b.key('Escape'); assert.ok(await b.js(`return document.querySelector('#drawer').hidden`))
  })
  await step('Lưu, hoàn tác, bỏ hết', async () => { await b.click('[data-act="save"]'); await ok(); await toast('lưu'); await b.click('[data-act="reset"]'); await has('.stage h1', 'Còn vướng 3'); await b.click('[data-act="undo"]'); await has('.stage h1', 'Đủ điều kiện nếu') })
  await step('So cách làm: đổi ưu tiên, dùng cách chịu tình huống tốt nhất', async () => {
    await nav('so-sanh', '.opts tbody tr'); await has('.title h1', 'cách đáng cân nhắc'); await b.click('[data-goal="cheap"]'); assert.match(await T('.pickd'), /25 triệu/); await pic('05-so-sanh', true)
    await b.click('[data-goal="firm"]'); assert.match(await T('.pickd'), /6\/7/); await b.click('[data-take]'); await b.until(`location.hash==='#thu'`); await has('.shocks p', '6/7')
  })
  await step('Gói không có cách nào thì nói rõ vướng ở đâu', async () => { await nav('so-sanh', '.opts'); await set('[data-pick]', 'IB2600465134-00'); await has('.blocked h2', 'hợp đồng tương tự'); await set('[data-pick]', VH); await b.until(`document.querySelector('.opts')`) })
  await step('Nút lùi và tiến của trình duyệt', async () => { await b.js(`history.back()`); await b.until(`location.hash==='#thu'&&document.querySelector('.stage')`); await b.js(`history.forward()`); await b.until(`location.hash==='#so-sanh'&&document.querySelector('.opts')`) })
  await step('Tải lại trang giữ nguyên phương án đang thử', async () => { await nav('thu', '.stage'); const n = await T('.sum dl'); await b.js(`location.reload()`); await wait(900); await b.until(`document.querySelector('.sum dl')`); assert.equal(await T('.sum dl'), n) })
  await step('Kế hoạch theo gói và file Word', async () => { await nav('ke-hoach', '.gantt li'); assert.match(await T('main'), /Chịu được 6 trong 7/); assert.ok(await N('.gantt li') >= 2); await pic('06-ke-hoach', true); await b.click('[data-act="docx"]'); await toast('Word') })
  await step('Cả danh mục: trúng gói khác, hỏi bằng câu, bảng và bộ lọc', async () => {
    await nav('thu', '.stage'); await b.click('[data-act="reset"]'); await has('.stage h1', 'Còn vướng 3')
    await b.js(`document.querySelector('[data-lever="jv-x"]').click();document.querySelector('[data-lever="doc-h2"]').click()`); await has('.stage h1', 'Đủ điều kiện nếu') // bấm liền hai việc, không được mất việc đầu
    await nav('danh-muc', '.card'); const n = +await T('.answer .big b'); assert.ok(n >= 7); await pic('07-danh-muc', true)
    await b.click(`[data-win="${BT}"]`); await has('.answer h1', 'trúng 1 gói'); await b.click(`[data-win="${VB}"]`); await has('.answer h1', 'trúng 2 gói'); assert.ok(await N('.card.lost') > 0); await pic('07-trung', true)
    await b.click('[data-act="undo"]'); await b.click('[data-act="undo"]'); await ready(n)
    await b.click('[data-act="view"]'); assert.equal(await N('.board tbody tr'), 10); await b.click('[data-filter="ok"]'); assert.equal(await N('.board tbody tr'), n); await b.click('[data-filter="all"]'); await b.click('[data-act="view"]')
    const ask = q => b.js(`const f=document.querySelector('#ask');f.q.value=${JSON.stringify(q)};f.requestSubmit()`)
    await ask('nếu trúng Ba Tri thì sao'); await has('.reply', 'Văn Hán'); await ask('hôm nay trời đẹp'); await has('.reply', 'Chưa hiểu')
    await b.click('[data-act="find"]'); await b.until(`document.querySelectorAll('.picks .opt-c').length>=3`, 20000); await pic('07-toi-uu', true)
  })
  await step('Thêm gói: báo lỗi, đọc, báo phần chưa đọc được, duyệt', async () => {
    await nav('goi-thau', '[data-act="add"]'); await b.click('[data-act="add"]'); await b.click('[data-how="text"]'); await pic('08-goi-thau')
    const read = s => b.js(`const f=document.querySelector('#read');f.text.value=${JSON.stringify(s)};f.requestSubmit()`)
    await read('ngắn'); await b.until(`document.querySelector('#rerr .err')`)
    await read(readFileSync('data/doc-thu/IB2500241604-00.txt', 'utf8')); await b.until(`document.querySelector('#review')`)
    assert.match(await T('.warn'), /hợp đồng tương tự/); assert.ok(await N('#doc .hit') > 0); await pic('09-duyet')
    await b.click('[data-act="approve"]'); await b.until(`location.hash==='#thu'&&document.querySelector('[data-pick]')?.value==='IB2500241604-00'`); assert.ok(await N('.stage .st.unknown') > 0)
  })
  await step('Xoá trống TNL thì kết quả thành chưa rõ, khôi phục mẫu được', async () => {
    await nav('nang-luc', '#company'); await field('company.liquid', ''); await nav('thu', '.stage'); await set('[data-pick]', VH); await b.until(`document.querySelector('.stage .st.unknown')`)
    await b.click('.menu summary'); await b.click('[data-act="demo"]'); await ok(); await toast('khôi phục'); await nav('danh-muc', '.card'); await b.until(`document.querySelectorAll('.card').length===10`)
  })
  await step('Hồ sơ mới bắt đầu trống: không mượn số của công ty mẫu', async () => {
    await b.click('.menu summary'); await b.click('[data-act="new"]'); await ok(`document.querySelector('#dialog [name=name]').value='Công ty thử nghiệm'`); await b.until(`document.querySelector('.who-n')?.textContent==='Công ty thử nghiệm'`)
    assert.equal(await live(), 0); assert.match(await T('#side'), /chưa rõ/); await pic('10-ho-so-trong')
  })
  await step('Khai hồ sơ làm engine đổi kết quả: chưa có gì 0, đủ năng lực thì mở gói', async () => {
    for (const y of [2025, 2024, 2023]) await field(`company.revenue.${y}`, '60000000000')
    await field('company.liquid', '40000000000'); await field('company.net_worth', '9000000000'); await field('company.defaults', '0'); await field('company.tax_done', 'true'); await field('company.warranty', 'true')
    assert.equal(await live(), 0) // chưa có hợp đồng và nhân sự
    const add = async (kind, i, o) => { await b.click(`[data-row-add="company.${kind}"]`); await b.until(`document.querySelector('[data-f="company.${kind}.${i}.name"]')`); await saved(); for (const [k, v] of Object.entries(o)) await field(`company.${kind}.${i}.${k}`, v) }
    await add('contracts', 0, { name: 'Đường liên huyện', grade: '3', value: '30000000000', completed: '2025-02-01' })
    for (const [i, role] of ['manager', 'tech', 'tech', 'safety'].entries()) await add('staff', i, { name: 'Người ' + (i + 1), role, years: '10', contracts: '5' })
    const n = await live(); assert.ok(n >= 3, `mới mở ${n} gói`); await pic('11-ho-so', true)
    await field('company.liquid', '100000000'); assert.ok(await live() < n); await field('company.liquid', '40000000000'); assert.equal(await live(), n)
  })
  await step('Chứng từ thiếu thành một quyết định; giả định trúng làm mất gói khác', async () => {
    const n = await live(); await b.js(`document.querySelector('[data-doc="company.contracts.0"]').click()`); await wait(400); await b.until(`+document.querySelector('#side .opt-n b').textContent<${n}`)
    await nav('danh-muc', '[data-lever-add]'); await b.js(`const e=document.querySelector('[data-lever-add]');e.value=[...e.options].find(o=>o.value.startsWith('tu-doc-')).value;e.dispatchEvent(new Event('change',{bubbles:true}))`); await ready(n)
    const w = await b.js(`const e=document.querySelector('.card [data-win]');e.click();return e.dataset.win`); await b.until(`document.querySelector('.card[data-code="${w}"].won')`); assert.ok(await N('.card.lost') > 0); await pic('12-ho-so-rieng')
  })
  await step('Đổi qua lại hai bộ dữ liệu, xoá hồ sơ riêng có hỏi lại', async () => {
    await b.click('.menu summary'); await b.click('[data-act="to-demo"]'); await has('.stage h1', 'Còn vướng'); await b.click('.menu summary'); await b.click('[data-act="to-own"]'); await b.until(`document.querySelector('.who-n')?.textContent==='Công ty thử nghiệm'`); assert.ok(await live() < 10)
    await b.click('.menu summary'); await b.click('[data-act="drop-own"]'); await ok(); await toast('Đã xoá'); await b.click('[data-act="demo-go"]'); await has('.stage h1', 'Còn vướng')
  })
  const pages = ['gioi-thieu', 'nang-luc', 'goi-thau', 'thu', 'so-sanh', 'ke-hoach', 'danh-muc']
  await step('Điện thoại 390px không tràn ngang ở cả bảy màn', async () => {
    await b.size(390, 844, true); await b.click('[data-lever="jv-x"]'); await wait(500)
    for (const [i, h] of pages.entries()) {
      await b.js(`location.hash='${h}'`); await wait(h === 'so-sanh' ? 1600 : 700)
      const over = await b.js(`return document.documentElement.scrollWidth-390`); await pic(`m${i}-${h}`, true); assert.ok(over <= 0, `${h} tràn ${over}px`)
    }
  })
  await step('Ô nhập và nút đều có tên cho trình đọc màn hình', async () => {
    const bad = await b.js(`const o=[];for(const h of ${JSON.stringify(pages)}){location.hash=h;await new Promise(r=>setTimeout(r,900));document.querySelectorAll('main input,main select,main textarea,main button,header button,header summary').forEach(e=>{if(!(e.getAttribute('aria-label')||e.labels?.length||e.textContent.trim()))o.push(h+':'+e.outerHTML.slice(0,80))})}return o`)
    assert.deepEqual(bad, [])
  })
  const real = b.errors.filter(e => !/status of 422/.test(e)); assert.deepEqual(real, [])
  console.log(`${steps.length} bước đạt, không có lỗi JavaScript`)
} catch (e) { console.error('HỎNG sau bước:', steps.at(-1), '\n', e.message, b.errors); if (shots) await b.shot(join(shots, 'hong.png')); process.exitCode = 1 }
finally { await b.close(); srv.kill(); await wait(400); try { rmSync(dir, { recursive: true, force: true }) } catch { /* không ảnh hưởng kết quả */ } }
