// Màn Năng lực: hồ sơ công ty và đối tác. Sửa xong là lưu và tính lại ngay.
import { $, $$, api, attr, guard, H, h, icon, KIND, ROLE, toast, unvnd, vnd } from './util.js'
import { refresh, reload, S } from './state.js'

const GRADE = { '': 'Không áp dụng', 1: 'Cấp I', 2: 'Cấp II', 3: 'Cấp III', 4: 'Cấp IV' }
const get = p => p.split('.').reduce((a, k) => a?.[k], S.ws)
const money = (p, label) => H`<input class="num" data-f="${p}" data-as="money" inputmode="numeric" aria-label="${label}" placeholder="chưa khai" value="${vnd(get(p))}">`
const num = (p, label, min = 0) => H`<input class="num" type="number" step="any" min="${min}" data-f="${p}" data-as="num" aria-label="${label}" value="${get(p) ?? ''}">`
const text = (p, label, ph = '') => H`<input data-f="${p}" data-as="text" aria-label="${label}" placeholder="${ph}" value="${get(p) ?? ''}">`
const pickOne = (p, label, opts, as = 'text') => H`<select data-f="${p}" data-as="${as}" aria-label="${label}">${Object.entries(opts).map(([k, n]) => H`<option value="${k}" ${attr(String(get(p) ?? '') === k, 'selected')}>${n}</option>`)}</select>`
const yes = (p, label) => pickOne(p, label, { '': 'Chưa khai', true: 'Có', false: 'Không' }, 'bool')
const del = (p, i, what) => H`<button class="x-btn small" type="button" data-row-del="${p}.${i}" aria-label="Xoá ${what}">×</button>`
const add = (p, kind, label) => H`<button class="btn small" type="button" data-row-add="${p}" data-kind="${kind}">${icon('plus')}${label}</button>`
const BLANK = {
  contracts: () => ({ id: 'H' + Date.now(), name: '', kind: 'road', grade: 4, value: 0, completed: null, missing: [] }),
  ongoing: () => ({ id: 'D' + Date.now(), name: '', unpaid: 0, months_left: 6 }),
  staff: () => ({ id: 'N' + Date.now(), name: '', role: 'manager', kinds: ['road'], years: 0, contracts: 0 }),
}

function party(p) {
  const c = get(p), who = p === 'company' ? '' : c.name + ', '
  return H`<section class="sec" id="s-${p}-fin"><h2>Tài chính</h2><p class="muted">Lấy từ báo cáo tài chính. Đơn vị đồng.</p><div class="fields">${Object.keys(c.revenue).sort().reverse().map(y => H`<label>Doanh thu ${y}${money(`${p}.revenue.${y}`, `${who}doanh thu ${y}`)}</label>`)}<label>Tổng nguồn lực tài chính (TNL)${money(p + '.liquid', who + 'tổng nguồn lực tài chính')}<small>Tiền, hạn mức tín dụng và tài sản dễ chuyển thành tiền</small></label><label>Tài sản ròng${money(p + '.net_worth', who + 'tài sản ròng')}<small>Phải dương mới đạt tư cách</small></label></div></section>
  <section class="sec" id="s-${p}-done"><h2>Hợp đồng đã hoàn thành</h2><p class="muted">Dùng để chứng minh hợp đồng tương tự. Hợp đồng thiếu chứng từ thì chưa được tính.</p>${c.contracts.length ? H`<div class="sheet"><table><thead><tr><th>Tên hợp đồng</th><th>Loại</th><th>Cấp</th><th class="num">Giá trị (đồng)</th><th>Hoàn thành</th><th>Chứng từ</th><th></th></tr></thead><tbody>${c.contracts.map((k, i) => { const q = `${p}.contracts.${i}`, n = k.name || 'hợp đồng ' + (i + 1); return H`<tr><td>${text(q + '.name', 'Tên ' + n, 'Tên hợp đồng')}</td><td>${pickOne(q + '.kind', n + ', loại', KIND)}</td><td>${pickOne(q + '.grade', n + ', cấp', GRADE, 'num')}</td><td>${money(q + '.value', n + ', giá trị')}</td><td><input type="date" data-f="${q}.completed" data-as="text" aria-label="${n}, ngày hoàn thành" value="${k.completed || ''}"></td><td><label class="tick"><input type="checkbox" data-doc="${q}" ${attr(!k.missing.length, 'checked')}>${k.missing.length ? 'Thiếu ' + k.missing.join(', ') : 'Đủ'}</label></td><td>${del(p + '.contracts', i, n)}</td></tr>` })}</tbody></table></div>` : ''}${add(p + '.contracts', 'contracts', 'Thêm hợp đồng')}</section>
  <section class="sec" id="s-${p}-run"><h2>Hợp đồng đang làm</h2><p class="muted">Phần chưa thanh toán chia số tháng còn lại sẽ trừ vào nguồn lực tài chính.</p>${c.ongoing.length ? H`<div class="sheet"><table><thead><tr><th>Tên hợp đồng</th><th class="num">Chưa thanh toán (đồng)</th><th class="num">Tháng còn lại</th><th></th></tr></thead><tbody>${c.ongoing.map((k, i) => { const q = `${p}.ongoing.${i}`, n = k.name || 'hợp đồng ' + (i + 1); return H`<tr><td>${text(q + '.name', 'Tên ' + n, 'Tên hợp đồng')}</td><td>${money(q + '.unpaid', n + ', chưa thanh toán')}</td><td>${num(q + '.months_left', n + ', tháng còn lại', 0.5)}</td><td>${del(p + '.ongoing', i, n)}</td></tr>` })}</tbody></table></div>` : ''}${add(p + '.ongoing', 'ongoing', 'Thêm hợp đồng đang làm')}</section>
  <section class="sec" id="s-${p}-crew"><h2>Nhân sự chủ chốt</h2><p class="muted">Mỗi người chỉ xếp được cho một gói trong cùng thời gian.</p>${c.staff.length ? H`<div class="sheet"><table><thead><tr><th>Tên hoặc mã</th><th>Vai trò</th><th>Lĩnh vực</th><th class="num">Số năm</th><th class="num">Hợp đồng tương tự</th><th></th></tr></thead><tbody>${c.staff.map((k, i) => { const q = `${p}.staff.${i}`, n = k.name || 'người ' + (i + 1); return H`<tr><td>${text(q + '.name', 'Tên ' + n, 'Ví dụ: Chỉ huy trưởng 1')}</td><td>${pickOne(q + '.role', n + ', vai trò', ROLE)}</td><td><div class="kinds">${Object.entries(KIND).filter(([x]) => x !== 'other').map(([x, t]) => H`<label class="tick"><input type="checkbox" data-kind-of="${q}" value="${x}" aria-label="${n}, ${t}" ${attr(k.kinds.includes(x), 'checked')}>${t}</label>`)}</div></td><td>${num(q + '.years', n + ', số năm')}</td><td>${num(q + '.contracts', n + ', số hợp đồng')}</td><td>${del(p + '.staff', i, n)}</td></tr>` })}</tbody></table></div>` : ''}${add(p + '.staff', 'staff', 'Thêm người')}</section>
  <section class="sec" id="s-${p}-legal"><h2>Tư cách</h2><div class="fields"><label>Hợp đồng không hoàn thành do lỗi của mình${num(p + '.defaults', who + 'số hợp đồng không hoàn thành')}</label><label>Đã hoàn thành nghĩa vụ thuế${yes(p + '.tax_done', who + 'nghĩa vụ thuế')}</label>${p === 'company' && H`<label>Cam kết được nghĩa vụ bảo hành${yes(p + '.warranty', 'cam kết bảo hành')}</label>`}</div></section>`
}

const PARTS = [
  ['fin', 'Tài chính', c => { const m = Object.entries(c.revenue).filter(([, v]) => v == null).map(([y]) => 'doanh thu ' + y); if (c.liquid == null) m.push('TNL'); if (c.net_worth == null) m.push('tài sản ròng'); return m }],
  ['done', 'Hợp đồng đã hoàn thành', c => c.contracts.length ? c.contracts.filter(k => !k.completed || !k.value).map(k => `ngày hoặc giá trị của ${k.name || 'một hợp đồng'}`) : ['chưa khai hợp đồng nào']],
  ['run', 'Hợp đồng đang làm', () => []],
  ['crew', 'Nhân sự chủ chốt', c => Object.keys(ROLE).filter(r => !c.staff.some(k => k.role === r)).map(r => ROLE[r].toLowerCase())],
  ['legal', 'Tư cách', c => [c.defaults == null && 'lịch sử hợp đồng', c.tax_done == null && 'thuế', c.warranty == null && 'bảo hành'].filter(Boolean)],
]
export function sideHtml() {
  const c = S.ws.company, b = S.board
  return h`<div class="live"><p class="fine">Kết quả với hồ sơ này</p><p class="opt-n"><b>${b.base_open}</b><span>trong ${b.total} gói đủ điều kiện${b.unknown ? `, ${b.rows.filter(r => r.base === 'unknown').length} gói chưa rõ` : ''}</span></p></div>
  <ul class="parts-nav">${PARTS.map(([id, n, f]) => { const m = f(c); return H`<li class="${m.length ? 'no' : 'ok'}"><button data-jump="s-company-${id}">${icon(m.length ? 'unknown' : 'pass')}<span><b>${n}</b>${m.length > 0 && H`<small>Thiếu ${m.slice(0, 3).join(', ')}${m.length > 3 ? '...' : ''}</small>`}</span></button></li>` })}<li><button data-jump="s-partners">${icon('plus')}<span><b>Đối tác liên danh</b><small>${S.ws.partners.length} đối tác</small></span></button></li></ul>
  <a class="btn main" href="${b.total ? '#thu' : '#goi-thau'}">${b.total ? 'Thử quyết định' : 'Thêm gói thầu'}${icon('next')}</a><p class="fine" id="saved">Tự lưu sau mỗi lần sửa</p>`
}
export function profileView() {
  const c = S.ws.company
  return H`<div class="title"><div><h1>Năng lực của <span class="who-n">${c.name}</span></h1><p>${c.synthetic ? 'Công ty giả lập để xem thử. Bạn sửa được mọi ô, và khôi phục được bất cứ lúc nào.' : 'Khai tới đâu tính tới đó. Phần để trống cho kết quả "chưa rõ", không bị đoán thay.'}</p></div>${c.synthetic && H`<button class="btn" data-act="${S.ws.has_own ? 'to-own' : 'new'}">${S.ws.has_own ? 'Mở hồ sơ của tôi' : 'Lập hồ sơ của tôi'}</button>`}</div>
  <div class="prof"><div id="company">${party('company')}
    <section class="sec" id="s-partners"><h2>Đối tác liên danh</h2><p class="muted">Mỗi đối tác thành một quyết định "liên danh" để thử.</p>${S.ws.partners.map((p, i) => H`<details class="partner" data-p="${p.id}" ${attr(S.openP === p.id, 'open')}><summary><b>${p.name}</b>${p.synthetic && H`<span class="fine">giả lập</span>`}</summary><div class="in"><div class="fields"><label>Tên đối tác${text(`partners.${i}.name`, 'Tên đối tác')}</label></div>${party('partners.' + i)}<button class="btn small" type="button" data-row-del="partners.${i}">${icon('bin')}Bỏ đối tác này</button></div></details>`)}<button class="btn small" type="button" data-act="partner">${icon('plus')}Thêm đối tác</button></section></div>
  <aside class="side" id="side"></aside></div>`
}
export const drawSide = () => { const s = $('#side'); if (s) s.innerHTML = sideHtml() }

const save = async redraw => {
  const note = $('#saved'); if (note) note.textContent = 'Đang lưu'
  const y = scrollY
  try {
    await api('profile', { company: S.ws.company, partners: S.ws.partners }, 'PUT'); await reload()
    if (redraw) { S.redraw(); scrollTo(0, y) } else drawSide()
    if ($('#saved')) $('#saved').textContent = 'Đã lưu và tính lại'
  } catch (e) { await reload(); S.redraw(); scrollTo(0, y); toast(e.message) }
}
let queue = Promise.resolve(); const push = redraw => (queue = queue.then(() => save(redraw)))
const put = (path, v) => { const p = path.split('.'), k = p.pop(); p.reduce((a, x) => a[x], S.ws)[k] = v }

export const onProfile = guard(async t => {
  const d = t.dataset
  if (d.f) { const v = t.value.trim(); if (d.as === 'money') t.value = vnd(unvnd(v)); put(d.f, d.as === 'money' ? (unvnd(v) ?? (/\.(value|unpaid)$/.test(d.f) ? 0 : null)) : d.as === 'num' ? (v === '' ? null : +v) : d.as === 'bool' ? (v === '' ? null : v === 'true') : v || (/\.name$/.test(d.f) ? '' : null)); await push(false) }
  else if (d.doc) { get(d.doc).missing = t.checked ? [] : ['biên bản nghiệm thu']; await push(true) }
  else if (d.kindOf) { get(d.kindOf).kinds = $$(`[data-kind-of="${d.kindOf}"]:checked`).map(x => x.value); await push(false) }
  else return false
  return true
})
export const onRow = guard(async d => {
  S.openP = $('.partner[open]')?.dataset.p
  if (d.rowAdd) { get(d.rowAdd).push(BLANK[d.kind]()); await push(true); const r = $$(`[data-f^="${d.rowAdd}."][data-f$=".name"]`).at(-1); r?.focus() }
  else { const p = d.rowDel.split('.'), i = +p.pop(); get(p.join('.')).splice(i, 1); await push(true) }
})
export const addPartner = guard(async name => {
  const id = 'P' + Date.now(); S.openP = id
  S.ws.partners.push({ id, name, synthetic: false, revenue: Object.fromEntries(Object.keys(S.ws.company.revenue).map(y => [y, null])), liquid: null, net_worth: null, defaults: null, tax_done: null, warranty: null, contracts: [], ongoing: [], staff: [] })
  await push(true); $(`.partner[data-p="${id}"]`)?.scrollIntoView({ block: 'start' })
})
