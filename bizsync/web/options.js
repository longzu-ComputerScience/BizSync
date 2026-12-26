// Bộ quyết định cho cả danh mục, và màn Kế hoạch.
import { api, bn, day, guard, H, icon, same, tr, WORD } from './util.js'
import { blank, L, leverName, P, S, T } from './state.js'

export const fp = { max_changes: 3, max_days: 30, min_share: 50 }
const PICK = { lean: ['Ít việc nhất', 'Đủ mục tiêu với ít thay đổi nhất'], wide: ['Mở nhiều nhất', 'Nhiều gói đủ điều kiện nhất'], steady: ['Vững khi trúng', 'Trúng rồi vẫn còn nhiều gói để theo'] }
const noWins = s => ({ ...s, wins: [] }), norm = s => ({ l: [...s.levers].sort(), s: s.levers.filter(l => L(l)?.type === 'partner').sort().map(l => s.shares[l] ?? L(l).share), c: [...s.credits].sort() }), alike = (a, b) => same(norm(a), norm(b))
const scOf = p => ({ ...blank(), levers: p.levers, shares: p.shares, credits: p.credits })
async function loadCols() {
  const list = [['Hiện tại', 'Chưa làm gì', blank()]]
  if (S.found) for (const k of ['lean', 'wide', 'steady']) { const p = S.found.picks[k]; if (p) list.push([...PICK[k], scOf(p), p]) }
  const now = noWins(S.sc)
  if (!same(now, blank()) && !list.some(x => alike(x[2], now))) list.push(['Đang thử', 'Quyết định đang bật', now])
  S.ws.options.forEach(o => list.push([o.name, 'Đã lưu', o.scenario]))
  S.cols = await Promise.all(list.map(async ([n, d, s, p]) => ({ n, d, s, p, b: await api('board', s) })))
}
export const search = guard(async () => { S.found = await api('search', fp); S.cols = null; await loadCols() })
export const recols = guard(async () => { S.cols = null; await loadCols() })

const kept = b => b.rows.reduce((s, r) => s + (r.status === 'pass' ? (T(r.code).price || 0) * r.share / 100 : 0), 0)
const held = b => { const g = Object.values(b.cross.grid).map(r => Object.values(r).filter(v => v.status === 'pass').length); return g.length ? [Math.min(...g), g.length - 1] : [0, 0] }
export const names = s => [...s.levers.filter(L).map(l => L(l).title + (L(l).type === 'partner' ? `, nhận ${s.shares[l] ?? L(l).share}%` : '')), ...s.credits.filter(T).map(c => 'Cam kết tín dụng cho ' + T(c).short), ...s.wins.filter(T).map(c => 'Giả định trúng ' + T(c).short)]
function pick(c, i) {
  const [lo, all] = held(c.b), use = alike(c.s, S.sc), n = names(c.s)
  return H`<article class="opt-c${use ? ' cur' : ''}"><header><h2>${c.n}</h2><p class="fine">${c.d}</p></header>
    <p class="opt-n"><b>${c.b.open}</b><span>trong ${c.b.total} gói đủ điều kiện</span></p>
    <dl><div><dt>Trúng một gói, ít nhất còn</dt><dd>${lo}/${all} gói</dd></div><div><dt>Phần việc công ty giữ</dt><dd>${bn(kept(c.b), 0)} tỷ</dd></div>${c.p && H`<div><dt>Việc lâu nhất</dt><dd>${c.p.days} ngày</dd></div>`}</dl>
    <h3>Phải làm</h3>${n.length ? H`<ul>${n.map(x => H`<li>${x}</li>`)}</ul>` : H`<p class="muted">Không cần làm gì thêm</p>`}
    ${use ? H`<p class="fine">Đang dùng</p>` : H`<button class="btn${c.p ? ' main' : ''}" data-col="${i}">Dùng phương án này</button>`}${c.d === 'Đã lưu' && H`<button class="link" data-drop="${c.n}">Xoá</button>`}</article>`
}
function curve() {
  const c = S.found.curve, W = 380, HH = 200, m = Math.max(...c.map(p => p.open), 1), X = i => 34 + i * (W - 60) / Math.max(1, c.length - 1), Y = v => 26 + (1 - v / m) * (HH - 68)
  return H`<svg viewBox="0 0 ${W} ${HH}" role="img" aria-label="Số gói đủ điều kiện tốt nhất: ${c.map(p => p.changes + ' thay đổi được ' + p.open + ' gói').join(', ')}"><path d="M20 ${Y(0)}H${W - 8}" stroke="#C9CBDD"/><polyline fill="none" stroke="#D9480F" stroke-width="2.500" points="${c.map((p, i) => X(i) + ',' + Y(p.open)).join(' ')}"/>
  ${c.map((p, i) => H`<circle cx="${X(i)}" cy="${Y(p.open)}" r="5" fill="#fff" stroke="#D9480F" stroke-width="2.500"/><text x="${X(i)}" y="${Y(p.open) - 12}" text-anchor="middle" font-size="16" font-weight="700" fill="#1B1D3A">${p.open}</text><text x="${X(i)}" y="${Y(0) + 20}" text-anchor="middle" font-size="13" fill="#62657F">${p.changes}</text>`)}<text x="${W / 2}" y="${HH - 2}" text-anchor="middle" font-size="13" fill="#62657F">Số thay đổi phải làm</text></svg>`
}
export function optView() {
  const f = S.found, cols = S.cols, flat = f && f.curve.length > 1 && f.curve.at(-1).open === f.curve.at(-2).open
  return H`<form class="sentence" id="find">Tìm trong tối đa <input type="number" name="max_changes" aria-label="Tối đa số thay đổi" min="1" max="5" value="${fp.max_changes}"> thay đổi, mỗi việc xong trong <input type="number" name="max_days" aria-label="Số ngày tối đa cho mỗi việc" min="1" max="120" value="${fp.max_days}"> ngày, công ty giữ ít nhất <input type="number" name="min_share" aria-label="Phần trăm công ty giữ khi liên danh" min="20" max="80" step="5" value="${fp.min_share}">% khi liên danh. <button class="btn small">Tìm lại</button></form>
  ${!cols ? H`<p class="loading">Đang thử các tổ hợp</p>` : H`<div class="picks">${cols.map((c, i) => i > 0 && pick(c, i))}</div>
  <div class="two"><section><h3>Làm thêm có đáng không</h3><p class="muted">Số gói đủ điều kiện nhiều nhất theo số thay đổi, sau khi thử ${f.tried} tổ hợp.${flat ? ` Thay đổi thứ ${f.curve.at(-1).changes} không mở thêm gói nào.` : ''}</p>${curve()}</section>
  <section><h3>Từng gói dưới từng phương án</h3><div class="sheet opt"><table><thead><tr><th></th>${cols.map(c => H`<th scope="col">${c.n}</th>`)}</tr></thead><tbody>${S.board.rows.map(r => H`<tr><td>${T(r.code).short}</td>${cols.map(c => { const x = c.b.rows.find(q => q.code === r.code); return H`<td class="${x.status}">${icon(x.status)}<span class="skip">${WORD[x.status]}</span></td>` })}</tr>`)}</tbody></table></div></section></div>`}`
}

const list = xs => xs.join(' hoặc ')
export function planView() {
  const p = S.plan, f = p?.focus
  if (!S.board.total) return H`<div class="empty-page"><h1>Chưa có gì để lập kế hoạch</h1><p>Thêm gói thầu, thử vài quyết định, rồi quay lại đây.</p><a class="btn hot" href="#goi-thau">Thêm gói thầu</a></div>`
  if (!p) return H`<p class="loading">Đang lập kế hoạch</p>`
  const ok = f.status === 'pass', span = Math.max(f.left, f.days, 1), gap = x => x.status === 'unknown' ? 'chưa rõ' : x.unit === 'vnd' ? `có ${bn(x.have, 2)} tỷ, cần ${bn(x.need, 2)} tỷ` : `${x.have} trên ${x.need}`
  return H`<div class="title"><div><h1>Kế hoạch dự thầu gói ${f.short}</h1><p>${ok ? `${f.partner ? `Liên danh với ${f.partner}, công ty nhận ${f.share}% phần việc` : 'Dự độc lập'}. ${f.todo.length ? `Chuẩn bị hết ${tr(f.cost)}${f.unpriced ? ` và ${f.unpriced} việc chưa khai chi phí` : ''}, xong sau ${f.days} ngày.` : 'Hồ sơ hiện tại đã đủ, không cần thêm việc.'}` : 'Phương án này chưa đủ điều kiện. Kế hoạch dưới đây còn phần thiếu.'}</p></div><button class="btn hot" data-act="docx">${icon('file')}Tải bản Word</button></div>
  ${!ok && H`<div class="warn"><b>Còn thiếu</b><ul>${f.gaps.map(x => H`<li>${x.what}: ${gap(x)}</li>`)}</ul><div class="acts"><a class="btn small" href="#thu">Thử tiếp</a><a class="btn small" href="#so-sanh">Xem cách mở gói này</a></div></div>`}
  <section class="plan-s"><h2>Việc phải làm</h2>${f.todo.length ? H`<ol class="gantt" style="--han:${f.left / span * 100}%">${f.todo.map(t => H`<li class="${t.late ? 'late' : ''}"><div><b>${t.title}</b><p>${t.detail}</p></div><div class="g-t"><i class="${t.must ? 'must' : ''}" style="width:${Math.max(3, t.days / span * 100)}%"></i></div><p class="g-n"><b>${t.days} ngày${t.late ? ', trễ hạn' : ''}</b><span>${tr(t.cost)}</span><span>${t.must ? 'Bắt buộc' : 'Tăng sức chịu'}</span></p></li>`)}</ol><p class="fine">Các việc làm song song. Vạch đứng là hạn đóng thầu, còn ${f.left} ngày.</p>` : H`<p class="empty">Chưa bật quyết định nào. <a href="#so-sanh">So các cách làm</a> hoặc tự thử ở <a href="#thu">Thử quyết định</a>.</p>`}</section>
  <div class="two-c"><section class="plan-s"><h2>Hồ sơ chứng minh</h2><ul class="proofs">${f.proof.map(x => H`<li class="${x.ok ? 'pass' : 'fail'}">${icon(x.ok ? 'pass' : 'fail')}<div><b>${x.what}</b><p>${x.need}</p><details><summary>Căn cứ đang dùng</summary><ul class="parts">${x.parts.map(q => H`<li>${q}</li>`)}</ul></details></div></li>`)}</ul></section>
  <aside>${ok && H`<section class="plan-s"><h2>Nếu có chuyện xấu</h2><p>Chịu được ${f.held} trong ${f.of} tình huống đã thử.</p>${f.risks.length > 0 && H`<ul class="risks">${f.risks.map(r => H`<li><b>${r.title}</b><small>${r.case ? r.case + ', ' : ''}hỏng ở ${r.why.join(', ')}</small><span>${r.fix.length ? `Dự phòng: ${list(r.fix.map(x => x[0].toLowerCase() + x.slice(1)))}` : 'Không việc đơn lẻ nào bù được, phải tránh trước'}</span></li>`)}</ul>`}</section>`}
  <section class="plan-s"><h2>Phần cần người xét</h2><p class="muted">${f.manual.length ? f.manual.join('. ') + '.' : 'Thiết bị, bằng cấp, đề xuất kỹ thuật và giá chào.'}</p></section></aside></div>
  <details class="more" id="m-all"><summary>Cùng các quyết định này: ${p.base} thành ${p.open} trong ${p.total} gói đủ điều kiện</summary><div class="sheet"><table><thead><tr><th>Gói</th><th>Cách dự</th><th>Phụ thuộc vào</th><th>Đóng thầu</th></tr></thead><tbody>${p.go.map(g => H`<tr><td><b>${g.short}</b> <span class="muted">${bn(g.price)} tỷ</span></td><td>${g.partner ? `Liên danh ${P(g.partner)?.name ?? g.partner}, nhận ${g.share}%` : 'Độc lập'}</td><td>${g.because.map(leverName).join(', ') || H`<span class="muted">${g.planned ? 'Một trong các việc ở trên' : 'Không'}</span>`}</td><td>${day(g.closing)}</td></tr>`)}</tbody></table></div>${p.risks.length > 0 && H`<ul class="parts">${p.risks.map(r => H`<li>Nếu trúng <b>${r.win}</b> thì mất ${r.lose.join(', ')}</li>`)}</ul>`}</details>
  <p class="fine">${S.ws.mode === 'mau' ? 'Bộ mẫu dùng gói thật, nhiều gói đã đóng thầu, nên kế hoạch này để minh hoạ. ' : ''}Đây là phép tính theo điều kiện đã đọc, không phải kết luận pháp lý và không dự đoán khả năng thắng thầu.</p>`
}
