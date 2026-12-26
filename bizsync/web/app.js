// Khung ứng dụng: điều hướng, sự kiện, hộp thoại.
import { $, $$, api, ask, guard, H, h, icon, put, RN, same, toast, unvnd, vnd } from './util.js'
import { blank, change, choose, L, left, live, now, reload, S, setLeft, T, toggle, undo } from './state.js'
import { boardView, closeDrawer, dr, openDrawer } from './mang.js'
import { fp, planView, recols, search } from './options.js'
import { fq, labView, loadPaths, pathView } from './thu.js'
import { addPartner, drawSide, onProfile, onRow, profileView } from './profile.js'
import { goto, tenderView } from './tenders.js'
import { heroHtml, landingView } from './landing.js'

const VIEWS = { 'gioi-thieu': landingView, 'nang-luc': profileView, 'goi-thau': tenderView, 'thu': labView, 'so-sanh': pathView, 'ke-hoach': planView, 'danh-muc': boardView }
const page = () => { const p = location.hash.slice(1); return VIEWS[p] ? p : 'gioi-thieu' }
const KEEP = ['data-lever', 'data-credit', 'data-share', 'data-win', 'data-act', 'data-filter', 'data-how', 'data-shock', 'data-goal', 'data-pick', 'data-left', 'data-lever-add']
function render() {
  const m = $('#main'), a = document.activeElement, p = page(), id = a && m.contains(a) ? KEEP.map(k => a.hasAttribute(k) && `[${k}="${CSS.escape(a.getAttribute(k))}"]`).find(Boolean) : null
  const open = $$('details.more[open]').map(d => d.id)
  document.body.className = p === 'gioi-thieu' ? 'landing' : 'app'
  morph(m, put(VIEWS[p]())); if (p === 'nang-luc') drawSide()
  open.forEach(i => { const d = $('#' + i); if (d) d.open = true })
  $$('#top nav a').forEach(x => x.hash.slice(1) === p ? x.setAttribute('aria-current', 'page') : x.removeAttribute('aria-current'))
  const cur = $('#top nav [aria-current]'), bar = $('#top nav'); if (cur) bar.scrollLeft = cur.offsetLeft - bar.offsetLeft - 60
  who(); if (id) $(id, m)?.focus({ preventScroll: true })
}
S.redraw = live.render = render
function who() {
  const { ws } = S, own = ws.mode === 'rieng'
  $('#who').innerHTML = h`<details class="menu"><summary>${own ? ws.company.name : 'Dữ liệu mẫu'}${icon('down')}</summary><div>${own ? H`<button data-act="to-demo">Mở dữ liệu mẫu</button><button data-act="rename">Đổi tên công ty</button><button data-act="drop-own">Xoá hồ sơ này</button>` : H`<button data-act="${ws.has_own ? 'to-own' : 'new'}">${ws.has_own ? 'Mở hồ sơ của tôi' : 'Lập hồ sơ công ty'}</button><button data-act="demo">Khôi phục dữ liệu mẫu</button>`}</div></details>`
}
let timer
const go = guard(async () => {
  clearInterval(timer); S.prev = null; S.reply = ''; closeDrawer(); const p = page()
  S.shock = null
  if (p === 'gioi-thieu') { S.bits = '0000'; S.story ||= await api('story') }
  if (p === 'goi-thau' && !S.samples) S.samples = await api('samples')
  if (p === 'ke-hoach' && S.code) { S.plan = null; render(); S.plan = await api('plan' + focus(), S.sc) }
  if (p === 'so-sanh' && S.code) { S.paths = null; render(); await loadPaths() }
  if (p === 'danh-muc' && S.found) await recols()
  if (page() !== p) return
  render(); scrollTo(0, 0)
  // Tự diễn một lượt để người xem hiểu hình, dừng ngay khi họ bấm
  if (p === 'gioi-thieu' && !matchMedia('(prefers-reduced-motion:reduce)').matches) { const play = ['1000', '1100']; timer = setInterval(() => { if (play.length) bits(play.shift()); else clearInterval(timer) }, 1900) }
})
const focus = () => `?code=${encodeURIComponent(S.code)}&left=${left()}`
const bits = b => { S.bits = b; const s = $('#hero'); if (!s) return; const a = document.activeElement, f = s.contains(a) && a.dataset.bit, w = $$('.vr-t i', s).length; morph(s, put(heroHtml()), w); if (f) $(`[data-bit="${f}"]`)?.focus() }
/** Vẽ lại mà vẫn thấy thanh chạy: đặt bề rộng cũ trước, rồi chuyển sang bề rộng mới. */
function morph(box, html) {
  const old = $$('.vr', box).map(r => $$('.vr-t i', r).map(i => [i.className, i.style.cssText]))
  box.innerHTML = html
  if (matchMedia('(prefers-reduced-motion:reduce)').matches) return
  $$('.vr', box).forEach((r, k) => $$('.vr-t i', r).forEach(i => { const o = old[k]?.find(x => x[0] === i.className); if (!o || o[1] === i.style.cssText) return; const to = i.style.cssText; i.style.cssText = o[1]; i.getBoundingClientRect(); i.style.cssText = to }))
}
const to = p => { if (location.hash === '#' + p) return go(); location.hash = p }
const mode = async (m, p) => { if (S.ws.mode !== m) await api('mode', { mode: m }); await reload(); to(p) }
const read = async x => { S.draft = await api('extract', x); render(); scrollTo(0, 0); const f = S.draft.tender.requirements.find(r => r.value > 1000 && r.source.line); if (f) goto(f.source.line); if (S.draft.note) toast(S.draft.note) }

const ACT = {
  reload: () => location.reload(), undo, reset: () => change(blank()),
  view() { S.view = S.view === 'the' ? 'bang' : 'the'; render() },
  add() { S.adding = !S.adding; render(); $('#add [data-how]')?.focus() },
  'demo-go': () => mode('mau', 'thu'), 'to-demo': () => mode('mau', 'thu'), async find() { $('#tim button').textContent = 'Đang thử các tổ hợp'; await search(); render() }, 'to-own': () => mode('rieng', 'nang-luc'),
  async new() {
    const r = await ask({ title: 'Lập hồ sơ công ty', text: 'Hồ sơ lưu trên máy này, tách khỏi dữ liệu mẫu.', body: H`<label>Tên công ty<input name="name" required maxlength="80" value="Công ty của tôi"></label><label class="tick"><input type="checkbox" name="with" checked>Thêm sẵn 10 gói thầu công khai để thử ngay</label>`, ok: 'Tạo hồ sơ' })
    if (!r) return; await api('own', { name: r.name, with_tenders: !!r.with }); await reload(); to('nang-luc'); toast('Đã tạo hồ sơ. Khai phần tài chính trước để thấy kết quả đầu tiên')
  },
  async rename() { const r = await ask({ title: 'Đổi tên công ty', body: H`<label>Tên công ty<input name="name" required maxlength="80" value="${S.ws.company.name}"></label>`, ok: 'Lưu' }); if (!r) return; await api('company', { ...S.ws.company, name: r.name }, 'PUT'); await reload(); render() },
  async 'drop-own'() { if (!await ask({ title: 'Xoá hồ sơ này?', text: `Hồ sơ, gói thầu và phương án của ${S.ws.company.name} sẽ bị xoá khỏi máy. Không hoàn tác được.`, ok: 'Xoá hồ sơ', danger: true })) return; await api('own', undefined, 'DELETE'); await reload(); to('gioi-thieu'); toast('Đã xoá hồ sơ riêng') },
  async demo() { if (!await ask({ title: 'Khôi phục dữ liệu mẫu?', text: 'Các thay đổi trên dữ liệu mẫu sẽ mất. Hồ sơ riêng của bạn không bị ảnh hưởng.', ok: 'Khôi phục' })) return; await api('reset', {}); localStorage.removeItem('bizsync.kich-ban.mau'); await reload(); render(); toast('Đã khôi phục dữ liệu mẫu') },
  async lever() {
    const og = S.ws.company.ongoing
    const r = await ask({ title: 'Tự đặt một quyết định', body: H`<label>Loại<select name="type" data-kind-pick><option value="liquid">Thêm vốn hoặc hạn mức tín dụng</option><option value="hire">Thuê thêm người</option>${og.length > 0 && H`<option value="settle">Quyết toán sớm một hợp đồng</option>`}</select></label>
      <div data-for="liquid"><label>Số tiền tăng thêm (tỷ đồng)<input name="amount" type="number" step="0.1" min="0.1" value="2"></label></div>
      <div data-for="hire" hidden><label>Vị trí<select name="role"><option value="manager">Chỉ huy trưởng</option><option value="tech">Kỹ thuật thi công</option><option value="safety">Cán bộ an toàn</option></select></label><div class="fields"><label>Số năm kinh nghiệm<input name="years" type="number" min="0" max="50" value="5"></label><label>Hợp đồng tương tự<input name="contracts" type="number" min="0" max="100" value="2"></label></div></div>
      <div data-for="settle" hidden><label>Hợp đồng<select name="ongoing">${og.map(o => H`<option value="${o.id}">${o.name}</option>`)}</select></label></div>
      <div class="fields"><label>Chi phí (triệu đồng)<input name="cost" type="number" min="0" placeholder="chưa khai"></label><label>Số ngày để xong<input name="days" type="number" min="0" max="365" value="10" required></label></div>`, ok: 'Thêm để thử' })
    if (!r) return
    const x = await api('levers', { type: r.type, role: r.role, years: +r.years, contracts: +r.contracts, amount: r.type === 'liquid' ? Math.round(r.amount * 1e9) : null, ongoing: r.ongoing || null, days: +r.days, cost: r.cost === '' ? null : Math.round(r.cost * 1e6) })
    const sc = toggle('levers', x.id, true); await reload(); await change({ ...sc }); toast('Đã thêm và bật quyết định')
  },
  async partner() { const r = await ask({ title: 'Thêm đối tác liên danh', body: H`<label>Tên đối tác<input name="name" required maxlength="80" value="Đối tác mới"></label>`, ok: 'Thêm' }); if (r) await addPartner(r.name) },
  async save() { const r = await ask({ title: 'Lưu phương án', body: H`<label>Tên phương án<input name="name" required maxlength="60" value="Phương án ${S.ws.options.length + 1}"></label>`, ok: 'Lưu' }); if (!r) return; S.ws.options = await api('options', { name: r.name, scenario: S.sc }); render(); toast('Đã lưu phương án') },
  async docx() { const b = await api('plan.docx' + focus(), S.sc), a = document.createElement('a'); a.href = URL.createObjectURL(b); a.download = 'ke-hoach-du-thau.docx'; a.click(); URL.revokeObjectURL(a.href); toast('Đã tạo file Word') },
  'drop-draft'() { S.draft = null; render() },
  fill() { const t = S.draft.tender; t.unread.forEach(k => k !== 'staff' && t.requirements.push({ type: k, value: null, years: 3, credit_allowed: k === 'finance', credit_value: null, kind: 'other', grade: null, count: 1, total: null, since: null, positions: [], source: { line: null, page: null, quote: '' }, checks: [{ ok: false, text: 'Do người dùng nhập' }] })); t.unread = []; render(); $$('.rq').at(-1).scrollIntoView({ block: 'center' }) },
  async approve() {
    try { const n = S.draft.tender.short, code = S.draft.tender.code, r = await api('tenders', S.draft); S.draft = null; S.adding = false; await reload(); await choose(code); to('thu'); toast(r.replaced ? `Đã cập nhật gói ${n}` : `Đã thêm gói ${n} vào danh mục`) } catch (e) { $('#aerr').innerHTML = h`<p class="err" role="alert">${e.message}</p>` }
  },
}
async function edit(id) {
  const l = L(id), own = id.startsWith('them-'), m = l.monthly != null
  const r = await ask({ title: l.title, body: H`<div class="fields"><label>${m ? 'Chi phí mỗi tháng (triệu đồng)' : 'Chi phí (triệu đồng)'}<input name="cost" type="number" step="any" min="0" placeholder="chưa khai" value="${(m ? l.monthly : l.cost) == null ? '' : (m ? l.monthly : l.cost) / 1e6}"></label><label>Số ngày để xong<input name="days" type="number" min="0" max="365" required value="${l.days}"></label></div>${own && H`<label class="tick"><input type="checkbox" name="drop">Xoá quyết định này</label>`}`, ok: 'Lưu' })
  if (!r) return
  const v = r.cost === '' ? null : Math.round(r.cost * 1e6)
  if (r.drop) await api('levers/' + id, undefined, 'DELETE'); else await api('levers/' + id, { days: +r.days, cost: m ? null : v, monthly: m ? v : null }, 'PUT')
  await reload(); render(); toast(r.drop ? 'Đã xoá quyết định' : 'Đã lưu và tính lại')
}
document.addEventListener('click', guard(async e => {
  const c = e.target.closest?.('circle[data-sel]'); if (c) { S.sel = +c.dataset.sel; return render() }
  const m = $('.menu[open]'); if (m && !m.contains(e.target)) m.open = false
  if (e.target.id === 'veil') return closeDrawer()
  const b = e.target.closest('button'); if (!b || b.closest('dialog')) return; const d = b.dataset
  if ('close' in d) closeDrawer()
  else if (d.act) { if (m) m.open = false; await ACT[d.act]() }
  else if (d.bit) { clearInterval(timer); bits([...S.bits].map((x, i) => i === +d.bit ? (x === '1' ? '0' : '1') : x).join('')) }
  else if ('shock' in d) { S.shock = d.shock && S.shock !== d.shock ? d.shock : null; render(); if (S.shock) $('.stage').scrollIntoView({ block: 'nearest', behavior: 'smooth' }) }
  else if (d.critOpen) await openDrawer(S.code, d.critOpen)
  else if (d.try) { await choose(d.try); page() === 'thu' ? render() : to('thu') }
  else if (d.goal) { S.goal = d.goal; S.sel = null; render() }
  else if (d.sel) { S.sel = +d.sel; render(); $('.pickd').scrollIntoView({ block: 'nearest', behavior: 'smooth' }) }
  else if (d.take) { const o = S.paths.options[d.take]; await change({ ...S.sc, levers: o.ids.filter(L), shares: { ...S.sc.shares, ...o.shares }, credits: [...S.sc.credits.filter(c => c !== S.code), ...(o.ids.some(i => i.startsWith('credit:')) ? [S.code] : [])] }); to('thu') }
  else if (d.off) await change(toggle(d.off, d.id, false))
  else if (d.edit) await edit(d.edit)
  else if (d.tab) { await Promise.resolve(openDrawer(dr.code, d.tab)); $(`[data-tab="${d.tab}"]`)?.focus() }
  else if (d.open) await openDrawer(d.open, d.crit)
  else if (d.win) await change(toggle('wins', d.win, !now().wins.includes(d.win)))
  else if (d.filter) { S.filter = d.filter; render() }
  else if (d.way) { const u = $('#ways').list[d.way]; closeDrawer(); await change({ ...S.sc, levers: [...new Set([...S.sc.levers, ...u.set.filter(L)])], shares: { ...S.sc.shares, ...u.shares }, credits: [...new Set([...S.sc.credits, ...u.set.filter(x => x.startsWith('credit:')).map(x => x.slice(7))])] }); if (!['thu', 'danh-muc'].includes(page())) to('thu') }
  else if (d.col) { await change(S.cols[d.col].s); scrollTo({ top: 0, behavior: 'smooth' }) }
  else if (d.drop) { S.ws.options = await api('options/' + encodeURIComponent(d.drop), undefined, 'DELETE'); await recols(); render() }
  else if (d.del) { const n = T(d.del).short; if (!await ask({ title: `Bỏ gói ${n}?`, text: 'Gói sẽ ra khỏi danh mục và mọi phép tính.', ok: 'Bỏ gói', danger: true })) return; await api('tenders/' + d.del, undefined, 'DELETE'); await reload(); render() }
  else if (d.how) { S.how = d.how; render() }
  else if (d.sample) { b.classList.add('busy'); const x = new FormData(); x.set('text', (await api('samples/' + d.sample)).text); await read(x) }
  else if (d.goto) goto(d.goto)
  else if (d.jump) $('#' + d.jump)?.scrollIntoView({ behavior: 'smooth', block: 'start' })
  else if (d.rowAdd || d.rowDel) await onRow(d)
}))
document.addEventListener('focusin', e => { const q = e.target.closest?.('.rq[data-line]'); if (q?.dataset.line && !e.target.dataset.goto) goto(q.dataset.line) })
document.addEventListener('change', guard(async e => {
  const t = e.target, d = t.dataset, dt = S.draft?.tender
  if (d.lever) await change(toggle('levers', d.lever, t.checked))
  else if (d.credit) await change(toggle('credits', d.credit, t.checked))
  else if ('pick' in d) { await choose(t.value); if (page() === 'so-sanh') { render(); await loadPaths() } render() }
  else if ('left' in d) { setLeft(Math.max(0, Math.min(365, +t.value || 0))); render() }
  else if ('leverAdd' in d) { if (t.value) await change(toggle('levers', t.value, true)) }
  else if ('kindPick' in d) $$('[data-for]').forEach(x => { x.hidden = x.dataset.for !== t.value })
  else if (d.share) await change({ ...now(), shares: { ...now().shares, [d.share]: +t.value } })
  else if (t.type === 'file' && t.files.length) $('#fname').textContent = t.files[0].name
  else if (dt && d.t) dt[d.t] = d.as === 'money' ? unvnd(t.value) : t.type === 'number' ? (t.value ? +t.value : null) : t.value.trim()
  else if (dt && d.r) { const r = dt.requirements[d.r], v = d.as === 'money' ? unvnd(t.value) : t.value; if (r[d.k] !== v) { r[d.k] = v; if (r.source.quote && d.k === 'value') r.checks = [{ ok: false, text: 'Số do người dùng sửa, khác bản đọc được' }] } }
  else if (t.closest('#company')) return onProfile(t)
  if (d.as === 'money') t.value = vnd(unvnd(t.value))
}))
document.addEventListener('input', e => { if (e.target.dataset.share) e.target.closest('.share').querySelector('output').textContent = e.target.value + '%' })
document.addEventListener('submit', guard(async e => {
  const f = e.target; if (f.method === 'dialog') return
  e.preventDefault(); const btn = $('button:not([type=button])', f), was = btn.innerHTML; btn.disabled = true
  try {
    if (f.id === 'ask') {
      const q = f.q.value.trim(); if (!q) return
      const r = await api('ask', { text: q, scenario: S.sc }); S.reply = r.reply
      if (r.search) { await search(); render(); return $('#tim').scrollIntoView({ behavior: 'smooth' }) }
      same(r.scenario, S.sc) ? render() : await change(r.scenario, true); $('#ask input').focus()
    } else if (f.id === 'find-one') { for (const k in fq) fq[k] = +f[k].value; btn.textContent = 'Đang tìm'; await loadPaths(); render() }
    else if (f.id === 'find') { for (const k in fp) fp[k] = +f[k].value; $('.picks')?.classList.add('busy'); btn.textContent = 'Đang tìm'; await search(); render() }
    else if (f.id === 'read') { btn.textContent = 'Đang đọc'; const x = new FormData(f); if (f.file && !f.file.files.length) x.delete('file'); try { await read(x) } catch (er) { $('#rerr').innerHTML = h`<p class="err" role="alert">${er.message}</p>` } }
  } finally { if (btn.isConnected) { btn.disabled = false; btn.innerHTML = was } }
}))
for (const n of ['dragover', 'dragleave', 'drop']) document.addEventListener(n, e => { const z = e.target.closest?.('.drop'); if (!z) return; e.preventDefault(); z.classList.toggle('over', n === 'dragover'); if (n === 'drop' && e.dataTransfer.files.length) { $('input', z).files = e.dataTransfer.files; $('#fname').textContent = e.dataTransfer.files[0].name } })
document.addEventListener('keydown', e => {
  if (e.key === 'Escape' && $('.menu[open]')) $('.menu[open]').open = false
  if ($('#drawer').hidden) return
  if (e.key === 'Escape') closeDrawer()
  if (e.key === 'Tab') { const f = $$('button,a[href]', $('#drawer')).filter(x => !x.disabled), a = f[0], z = f.at(-1); if (e.shiftKey && document.activeElement === a) { e.preventDefault(); z.focus() } else if (!e.shiftKey && document.activeElement === z) { e.preventDefault(); a.focus() } }
})
addEventListener('hashchange', go)
try { await reload(); await go() } catch (e) { $('#main').innerHTML = h`<p class="loading">${e.message}</p><p class="center"><button class="btn" data-act="reload">Tải lại</button></p>` }
