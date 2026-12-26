// Màn Cả danh mục: cùng các quyết định ấy, mọi gói ra sao. Kèm ngăn bằng chứng dùng chung cho mọi màn.
import { $, H, h, api, attr, bn, CRIT, day, esc, FIELD, icon, raw, ROLE, same, vnd, WORD } from './util.js'
import { blank, L, leverName, S, T, via } from './state.js'
import { optView } from './options.js'

/* ---------- trạng thái từng gói ---------- */
export const kindOf = r => r.won ? 'won' : r.refused ? 'lost' : r.broken_by.length ? 'lost' : r.planned ? 'plan' : r.status
const LABEL = { won: 'Giả định trúng', lost: 'Mất vì đã trúng gói khác', plan: 'Đạt nếu làm xong', pass: 'Đủ điều kiện', fail: 'Chưa đủ', unknown: 'Chưa rõ' }
const ICO = { won: 'won', lost: 'fail', plan: 'pass', pass: 'pass', fail: 'fail', unknown: 'unknown' }
export const status = r => { const k = kindOf(r); return H`<span class="st ${k}">${icon(ICO[k])}${LABEL[k]}</span>` }
const gapText = (k, c) => c.need == null ? `${CRIT[k]}: văn bản đã đọc không có tiêu chí này` : c.unit === 'vnd' ? (c.status === 'unknown' ? `${CRIT[k]}: cần ${bn(c.need, 2)} tỷ, hồ sơ công ty chưa đủ dữ liệu` : `${CRIT[k]}: có ${bn(c.have, 2)} tỷ, cần ${bn(c.need, 2)} tỷ`) : c.unit === 'person' ? `${CRIT[k]}: bố trí được ${c.have} trên ${c.need} người` : `${CRIT[k]}: ${c.have} trên ${c.need} mục đạt`
function why(r) {
  const bad = Object.entries(r.cells).filter(([, c]) => c.status !== 'pass')
  if (r.won) return via(r)
  const cause = r.broken_by.length ? `Trúng ${r.broken_by.map(c => T(c).short).join(', ')} nên không còn đủ. ` : r.refused ? 'Không nhận thêm được. ' : ''
  if (bad.length) { const f = bad.find(([, c]) => c.status === 'fail') || bad[0]; return cause + gapText(...f) + (bad.length > 1 ? `, và ${bad.length - 1} tiêu chí khác` : '') }
  return via(r)
}
function card(r) {
  const t = T(r.code), k = kindOf(r), was = S.prev?.rows.find(x => x.code === r.code), moved = was && kindOf(was) !== k, cs = Object.keys(CRIT).filter(x => r.cells[x])
  return H`<li class="card ${k}${moved ? ' moved' : ''}" data-code="${r.code}"><button class="card-b" data-try="${r.code}"><b>${t.short}</b><small>${FIELD[t.field]}, ${t.price ? bn(t.price) + ' tỷ' : 'chưa rõ giá'}</small></button>
    <span class="pips" role="img" aria-label="${cs.map(x => CRIT[x] + ' ' + WORD[r.cells[x].status].toLowerCase()).join(', ')}">${cs.map(x => H`<i class="${r.cells[x].status}" title="${CRIT[x]}: ${WORD[r.cells[x].status].toLowerCase()}"></i>`)}</span>
    <div class="card-s">${status(r)}<span class="why">${why(r)}</span></div>
    ${r.won || r.refused || r.status === 'pass' ? H`<button class="btn small" data-win="${r.code}" aria-pressed="${r.won}">${r.won || r.refused ? 'Bỏ giả định trúng' : 'Giả định trúng'}</button>` : H`<button class="btn small" data-open="${r.code}">${k === 'lost' ? 'Cách giữ lại' : 'Vướng gì'}</button>`}</li>`
}

/* ---------- bảng tiêu chí ---------- */
function bar(c, base) {
  if (!c.need || c.unit === 'item') return ''
  const w = v => Math.max(0, Math.min(100, v / c.need * 66.66)), ghost = base && base.have != null && base.need && Math.abs(base.have / base.need - c.have / c.need) > .02
  return H`<span class="bar"><i style="width:${w(c.have)}%"></i>${ghost && H`<em style="left:${w(base.have / base.need * c.need)}%"></em>`}<u></u></span>`
}
function cellText(c) {
  if (c.need == null) return 'Chưa có dữ liệu'
  if (c.credit) return 'Có cam kết tín dụng'
  return c.unit === 'vnd' ? H`${bn(c.have)} <span>/ ${bn(c.need)} tỷ</span>` : H`${c.have} <span>/ ${c.need} ${c.unit === 'person' ? 'người' : 'mục'}</span>`
}
const table = rows => H`<div class="sheet board"><table><thead><tr><th>Gói thầu</th><th>Trạng thái</th>${Object.values(CRIT).map(c => H`<th>${c}</th>`)}</tr></thead><tbody>${rows.map(r => {
  const t = T(r.code)
  return H`<tr data-code="${r.code}"><td class="p"><button class="pk" data-open="${r.code}"><b>${t.short}</b><small>${FIELD[t.field]}, ${bn(t.price)} tỷ</small></button></td><td class="s">${status(r)}</td>${Object.keys(CRIT).map(k => { const c = r.cells[k]; return c ? H`<td class="c" data-l="${CRIT[k]}"><button class="cell ${c.status}" data-open="${r.code}" data-crit="${k}" aria-label="${t.short}, ${CRIT[k]}: ${WORD[c.status]}"><span class="v">${icon(c.status)}<span>${cellText(c)}</span></span>${bar(c, r.base_cells[k])}</button></td>` : H`<td class="c none"><span class="nil">Không yêu cầu</span></td>` })}</tr>`
})}</tbody></table></div><p class="fine">Vạch là mức gói yêu cầu. Bấm vào ô để xem phép tính và câu gốc.</p>`

/* ---------- quyết định đang bật và năng lực chung ---------- */
function active() {
  const { sc } = S, chip = (kind, id, text) => H`<li><span>${text}</span><button data-off="${kind}" data-id="${id}" aria-label="Bỏ ${text}">×</button></li>`
  const on = [...sc.levers.filter(L).map(i => chip('levers', i, L(i).title + (L(i).type === 'partner' ? `, nhận ${sc.shares[i] ?? L(i).share}%` : ''))), ...sc.credits.filter(T).map(c => chip('credits', c, 'Cam kết tín dụng cho ' + T(c).short)), ...sc.wins.filter(T).map(c => chip('wins', c, 'Giả định trúng ' + T(c).short))]
  const off = S.ws.levers.filter(l => !sc.levers.includes(l.id))
  return H`<div class="act"><ul class="chips" aria-label="Quyết định đang bật">${on.length ? on : H`<li class="none">Chưa bật quyết định nào</li>`}</ul>${off.length > 0 && H`<select data-lever-add aria-label="Thêm quyết định"><option value="">Thêm quyết định</option>${off.map(l => H`<option value="${l.id}">${l.title}</option>`)}</select>`}</div>`
}
function pool() {
  const r = S.board.resources, sum = k => r.finance.reduce((a, p) => a + (p[k] || 0), 0), known = r.finance.every(p => p.left != null), all = Math.max(sum('liquid'), sum('ongoing') + sum('won'), 1), w = v => Math.max(0, v / all * 100)
  return H`<div class="pool"><div><h3>Tài chính ${r.finance.length > 1 ? 'của công ty và đối tác' : 'của công ty'}</h3>${known ? H`<div class="stack"><i class="co" style="width:${w(sum('left'))}%"></i><i class="won" style="width:${w(sum('won'))}%"></i><i class="busy" style="width:${w(sum('ongoing'))}%"></i></div><p><b>${bn(sum('left'))} tỷ</b> còn trống trên ${bn(sum('liquid'))} tỷ${sum('won') > 0 ? `, gói giả định trúng chiếm ${bn(sum('won'))} tỷ` : ''}</p>` : H`<p class="muted">Chưa khai đủ. <a href="#nang-luc">Khai ở Năng lực</a></p>`}</div>
  <div><h3>Nhân sự chủ chốt còn rảnh</h3><p class="crews">${r.staff.map(s => { const n = s.own + s.hired + s.partner; return H`<span><b>${Math.max(0, n - s.busy)}/${n}</b> ${ROLE[s.role].toLowerCase()}</span>` })}</p></div></div>`
}

/* ---------- đầu trang: câu trả lời ---------- */
function answer() {
  const b = S.board, x = b.cross, wins = b.rows.filter(r => r.won).length, changed = !same(S.sc, blank())
  const names = f => b.rows.filter(f).map(r => T(r.code).short)
  if (wins) {
    const total = x.codes.length - wins, now = b.open - wins, gone = b.rows.filter(r => x.codes.includes(r.code) && !r.won && r.status !== 'pass').map(r => T(r.code).short)
    return { n: now, from: total, of: `trong ${total} gói còn lại`, title: `Nếu trúng ${wins} gói, còn dự tiếp được ${now} trong ${total} gói đang đủ điều kiện`, text: gone.length ? `Không còn dự được ${gone.join(', ')}.` : 'Không gói nào bị ảnh hưởng.' }
  }
  const gain = names(r => r.status === 'pass' && r.base !== 'pass'), lost = names(r => r.status !== 'pass' && r.base === 'pass')
  return { n: b.open, from: changed && b.base_open !== b.open ? b.base_open : null, of: `trong ${b.total} gói`, title: `${b.open} trong ${b.total} gói đủ điều kiện`, text: !b.total ? 'Chưa có gói thầu nào trong danh mục.' : !changed ? 'Đây là hiện trạng. Thêm một quyết định để xem gói nào mở ra.' : [gain.length && `Mở thêm ${gain.join(', ')}.`, lost.length && `Mất ${lost.join(', ')}.`].filter(Boolean).join(' ') || 'Chưa gói nào đổi trạng thái so với hiện tại.' }
}
const FILTERS = { all: ['Tất cả', () => true], won: ['Giả định trúng', r => r.won], ok: ['Đủ điều kiện', r => r.status === 'pass' && !r.won], no: ['Chưa đủ', r => r.status === 'fail'], ask: ['Chưa rõ', r => r.status === 'unknown'] }

export function boardView() {
  const b = S.board, a = answer(), rows = b.rows.filter(FILTERS[S.filter][1]), changed = !same(S.sc, blank())
  if (!b.total) return H`<div class="empty-page"><h1>Danh mục chưa có gói nào</h1><p>Thêm gói thầu để xem một quyết định ảnh hưởng tới nhiều gói ra sao.</p><a class="btn hot" href="#goi-thau">Thêm gói thầu</a></div>`
  return H`<div class="answer"><p class="big">${a.from != null && H`<s>${a.from}</s>${icon('next')}`}<b>${a.n}</b></p><div><h1>${a.title}</h1><p>${a.text}</p></div><div class="acts"><button class="btn quiet" data-act="undo" ${attr(!S.past.length, 'disabled')}>${icon('undo')}Hoàn tác</button><button class="btn quiet" data-act="reset" ${attr(!changed, 'disabled')}>Bỏ hết</button><button class="btn" data-act="save" ${attr(!changed, 'disabled')}>Lưu phương án</button></div></div>
  ${active()}
  <form class="ask" id="ask"><input name="q" autocomplete="off" maxlength="300" aria-label="Hỏi bằng câu" placeholder="Hỏi thử: nếu trúng Ba Tri thì sao?"><button class="btn">Hỏi</button></form>
  ${S.reply && H`<p class="reply" role="status">${S.reply}</p>`}
  <section aria-labelledby="h-port"><div class="port-h"><h2 id="h-port" class="skip">Danh mục gói</h2><div class="seg" role="group" aria-label="Lọc gói">${Object.entries(FILTERS).map(([k, [n, f]]) => { const c = b.rows.filter(f).length; return (c > 0 || k === 'all') && H`<button data-filter="${k}" aria-pressed="${S.filter === k}">${n} ${c}</button>` })}</div>
    <button class="link" data-act="view">${S.view === 'the' ? 'Xem bảng điều kiện' : 'Xem danh sách'}</button></div>
    ${!rows.length ? H`<p class="empty">Không có gói nào ở nhóm này.</p>` : S.view === 'the' ? H`<ul class="cards">${rows.map(card)}</ul>` : table(rows)}</section>
  ${pool()}
  <section class="sec-l" id="tim"><div class="sec-h"><div><h2>Bộ quyết định nào có lợi cho nhiều gói nhất</h2><p class="muted">Tính lại cả danh mục cho từng tổ hợp quyết định.</p></div>${!S.found && H`<button class="btn" data-act="find">Tìm trên cả danh mục</button>`}</div>${S.found && optView()}</section>
  <details class="more" id="m-cross"><summary>Trúng một gói thì các gói còn lại ra sao</summary>${cross()}</details>`
}
function cross() {
  const x = S.board.cross
  if (x.codes.length < 2) return H`<p class="empty">Cần ít nhất hai gói đủ điều kiện để so.</p>`
  return H`<p class="muted">Mỗi hàng là một lần giả định trúng. Thời gian làm coi như trùng nhau, giá trúng lấy bằng giá gói.</p><div class="cross"><table><thead><tr><th>Trúng gói</th>${x.codes.map(c => H`<th scope="col">${T(c).short}</th>`)}<th scope="col">Còn lại</th></tr></thead><tbody>${x.codes.map(w => { const row = x.grid[w], n = Object.values(row).filter(v => v.status === 'pass').length; return H`<tr><th scope="row">${T(w).short}</th>${x.codes.map(c => w === c ? H`<td><div class="x self"></div></td>` : H`<td><div class="x ${row[c].status}">${row[c].status === 'pass' ? 'Còn' : row[c].why.map(k => ({ finance: 'Tài chính', staff: 'Nhân sự' })[k] || CRIT[k]).join(', ')}</div></td>`)}<td class="sum">${n}/${x.codes.length - 1}</td></tr>` })}</tbody></table></div>`
}
/* ---------- ngăn bằng chứng ---------- */
let last; export const dr = { code: null }
export async function openDrawer(code, crit) {
  dr.code = code; const r = S.board.rows.find(x => x.code === code), t = T(code); if (!r) return
  crit = crit || Object.keys(CRIT).find(k => r.cells[k] && r.cells[k].status !== 'pass') || Object.keys(r.cells)[0]
  const d = $('#drawer'); if (d.hidden) last = document.activeElement
  const c = r.cells[crit], base = r.base_cells[crit], LEGAL = ['history', 'tax', 'net_worth', 'warranty']
  const reqs = t.requirements.filter(q => crit === 'legal' ? LEGAL.includes(q.type) : q.type === crit), mx = Math.max(c.have || 0, c.need || 0, base?.have || 0) * 1.05 || 1, w = v => Math.max(0, v / mx * 100)
  d.innerHTML = h`<div class="dh"><div>${status(r)}<h2 id="dtitle">${t.short}</h2><p class="muted">${t.name}</p></div><button class="x-btn" data-close aria-label="Đóng">×</button></div>
  <p class="fine">${t.code}. ${via(r)}. Đóng thầu ${day(t.closing)}.${t.months ? ' Thực hiện ' + t.months.toLocaleString('vi-VN', { maximumFractionDigits: 1 }) + ' tháng.' : ''}</p><div id="ways"></div>
  <div class="tabs" role="tablist">${Object.keys(CRIT).filter(k => r.cells[k]).map(k => H`<button role="tab" aria-selected="${k === crit}" data-tab="${k}" class="${r.cells[k].status}">${icon(r.cells[k].status)}${CRIT[k]}</button>`)}</div>
  <div class="dd">${c.unit === 'vnd' && H`<div class="ba ${c.status}"><span>Cần</span><span class="bar"><i style="width:${w(c.need)}%;background:#a4a7c4"></i></span><b>${bn(c.need, 2)} tỷ</b><span>Đang có</span><span class="bar"><i style="width:${w(c.have)}%"></i></span><b>${bn(c.have, 2)} tỷ</b>${base?.have != null && Math.abs(base.have - c.have) > 1e6 && H`<span>Ban đầu</span><span class="bar"><i style="width:${w(base.have)}%;background:#a9b5c4"></i></span><b>${bn(base.have, 2)} tỷ</b>`}</div>`}
  <h3>Phép tính</h3>${c.rule && H`<p class="muted">${c.rule}.</p>`}<ul class="parts">${c.parts.map(p => H`<li>${p}</li>`)}</ul>
  <h3>Câu gốc trong hồ sơ mời thầu</h3>${reqs.length ? reqs.map(q => H`${quote(q)}<p class="src">Dòng ${q.source.line ?? '?'}${q.source.page ? `, trang ${q.source.page}` : ''} của văn bản đã đọc${t.url && H`. <a href="${t.url}" target="_blank" rel="noopener">Mở nguồn</a>`}</p>${q.checks.map(k => H`<p class="chk ${k.ok ? 'ok' : 'no'}">${icon(k.ok ? 'pass' : 'unknown')}${k.text}</p>`)}`) : H`<p>Văn bản đã đọc không có tiêu chí này nên kết quả là chưa rõ. ${t.url && H`<a href="${t.url}" target="_blank" rel="noopener">Mở nguồn</a>`}</p>`}
  ${t.manual.length > 0 && H`<h3>Phần cần người xét</h3><p>${t.manual.join('. ')}.</p>`}</div>`
  d.hidden = $('#veil').hidden = false; $('[data-close]', d).focus()
  if (r.status !== 'pass' && !r.won) {
    const keep = kindOf(r) === 'lost', us = await (keep ? api('rescue/' + encodeURIComponent(code), S.sc) : api('unlocks/' + encodeURIComponent(code))).catch(() => null)
    if (us && dr.code === code && !d.hidden) { $('#ways').innerHTML = h`<h3>${keep ? 'Làm thêm một việc để giữ gói này' : 'Cách mở gói này từ hiện trạng'}</h3>${us.length ? us.slice(0, 4).map((u, i) => H`<div class="way"><span>${u.set.map(leverName).join(' và ')}${Object.values(u.shares).map(s => `, công ty nhận tối đa ${s}%`)}</span><button class="btn small" data-way="${i}">Thử</button></div>`) : H`<p class="muted">${keep ? 'Không một quyết định đơn lẻ nào giữ được gói này sau khi trúng.' : 'Không quyết định nào trong danh sách mở được gói này.'}</p>`}`; $('#ways').list = us }
  }
}
export function quote(q, max = 1500) {
  const s = q.source.quote, nums = [q.value, q.total].filter(v => v > 1000).flatMap(v => [vnd(v), v.toLocaleString('en-US')])
  let out = esc(s.length > max ? s.slice(0, max) + '...' : s); nums.forEach(n => { out = out.split(esc(n)).join(`<mark>${n}</mark>`) })
  return H`<blockquote>${raw(out)}</blockquote>`
}
export function closeDrawer() { $('#drawer').hidden = $('#veil').hidden = true; dr.code = null; last?.isConnected && last.focus() }
