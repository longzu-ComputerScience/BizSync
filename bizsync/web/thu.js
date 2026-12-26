// Phòng thử một gói và màn so cách làm. Kết quả lấy từ /api/lab và /api/paths.
import { $, api, attr, bn, CRIT, day, FIELD, guard, H, h, icon, tr } from './util.js'
import { L, leverName, left, P, S, T } from './state.js'
import { legend, meter, passed } from './vach.js'

export const picker = (id = 'pick') => H`<label class="picker"><span class="skip">Gói đang xét</span><select id="${id}" data-pick>${S.board.rows.map(r => H`<option value="${r.code}" ${attr(r.code === S.code, 'selected')}>${T(r.code).short}, ${T(r.code).price ? bn(T(r.code).price) + ' tỷ' : 'chưa rõ giá'}</option>`)}</select></label>`
export const emptyPage = what => H`<div class="empty-page"><h1>Chưa có gói thầu để ${what}</h1><p>Thêm ít nhất một gói. BizSync đọc điều kiện, bạn duyệt, rồi gói hiện ở đây.</p><a class="btn hot" href="#goi-thau">Thêm gói thầu</a></div>`
const facts = t => H`<p class="facts">${FIELD[t.field]}${t.months ? `, ${t.months.toLocaleString('vi-VN', { maximumFractionDigits: 1 })} tháng` : ''}. <button class="link" data-open="${t.code}">Xem điều kiện và câu gốc</button></p>`
const via = r => r.partner ? `Liên danh ${P(r.partner)?.name ?? r.partner}, công ty nhận ${r.share}%` : 'Dự độc lập'

/* ---------- một quyết định ---------- */
const DEFAULT = { hire: 'Thêm một người, không đổi điều kiện nào lúc này', credit: 'Ngân hàng cam kết đúng số tiền gói đòi hỏi, phần tài chính không còn phụ thuộc số dư', settle: 'Không đổi điều kiện nào lúc này', document: 'Không đổi điều kiện nào lúc này', partner: 'Không đổi điều kiện nào lúc này', liquid: 'Không đổi điều kiện nào lúc này' }
function effect(c) {
  const es = c.effect.filter(e => e.crit !== 'legal' || e.status !== e.was_status)
  if (!es.length) return DEFAULT[c.id.startsWith('credit:') ? 'credit' : L(c.id).type]
  return es.map(e => `${CRIT[e.crit]} ${e.credit ? 'có cam kết tín dụng' : e.unit === 'vnd' ? e.have === e.was ? 'được chia theo phần việc' : `${bn(e.was)} thành ${bn(e.have)} tỷ` : `${e.was} thành ${e.have}`}`).join('. ')
}
function choice(c) {
  const lv = L(c.id), credit = c.id.startsWith('credit:'), code = credit && c.id.slice(7), s = lv && (S.sc.shares[c.id] ?? lv.share), late = c.days > left(), v = S.lab
  return H`<li class="ch${c.on ? ' on' : ''}${!c.on && c.then === 'pass' && v.row.status !== 'pass' ? ' key' : ''}"><label class="sw"><input type="checkbox" role="switch" ${credit ? H`data-credit="${code}"` : H`data-lever="${c.id}"`} ${attr(c.on, 'checked')}><span><b>${credit ? 'Xin cam kết tín dụng' : lv.title}</b><small>${effect(c)}</small></span></label>
    <div class="ch-m"><span>${c.cost == null ? 'chưa khai chi phí' : c.cost ? tr(c.cost) : 'không tốn thêm'}</span><span class="${late ? 'late' : ''}">${c.days} ngày${late ? ', trễ hạn' : ''}</span>${!credit && H`<button class="link" data-edit="${c.id}" aria-label="Sửa chi phí và số ngày của ${lv.title}">Sửa</button>`}</div>
    ${!c.on && c.then === 'pass' && v.row.status !== 'pass' && H`<p class="hint">${icon('pass')}Bật việc này là đủ điều kiện</p>`}
    ${c.on && lv?.type === 'partner' && H`<div class="share"><label for="sh-${c.id}">Công ty nhận <output>${s}%</output> phần việc${v.row.partner === lv.partner && T(S.code).price ? H`, khoảng ${bn(T(S.code).price * s / 100)} tỷ` : ''}</label><input id="sh-${c.id}" type="range" min="20" max="80" step="5" value="${s}" data-share="${c.id}"></div>`}</li>`
}

/* ---------- màn thử ---------- */
export function labView() {
  if (!S.board.total) return emptyPage('thử')
  const v = S.lab, t = T(S.code), sh = S.shock && v.shocks.find(x => x.id === S.shock), cells = sh ? sh.cells : v.row.cells, base = sh ? v.row.cells : v.base.cells, [n, all] = passed(cells), ok = v.row.status === 'pass', on = v.on.length
  const held = v.shocks.filter(x => x.ok).length, days = left()
  const title = sh ? (sh.ok ? `Vẫn đủ điều kiện khi ${low(sh.title)}` : `Không còn đủ khi ${low(sh.title)}`) : ok ? (on ? 'Đủ điều kiện nếu làm xong các việc đã chọn' : 'Đang đủ điều kiện, chưa cần làm gì thêm') : n === all ? 'Đủ điều kiện' : `Còn vướng ${all - n} trong ${all} điều kiện`
  return H`<div class="bar-top"><div>${picker()}${facts(t)}</div><div class="acts"><button class="btn quiet" data-act="undo" ${attr(!S.past.length, 'disabled')}>${icon('undo')}Hoàn tác</button><button class="btn quiet" data-act="reset" ${attr(!on && !S.sc.levers.length && !S.sc.credits.length, 'disabled')}>Bỏ hết</button></div></div>
  <section class="stage ${sh ? (sh.ok ? 'pass' : 'fail') : v.row.status}" aria-live="polite"><div class="stage-h"><h1>${title}</h1>${sh ? H`<button class="btn small" data-shock="">Thôi thử tình huống này</button>` : H`<p>${via(v.row)}</p>`}</div>${meter(cells, base, { tag: 'button' })}${sh ? H`<p class="key"><span><i class="co"></i>Còn lại</span><span><i class="mat"></i>Mất đi${sh.case ? `, ca xấu nhất: ${sh.case}` : ''}</span><span><i class="thieu"></i>Còn thiếu</span></p>` : legend()}</section>
  <div class="two-c"><section aria-labelledby="h-ch"><div class="sec-h"><h2 id="h-ch">Quyết định để thử</h2><button class="btn small" data-act="lever">${icon('plus')}Tự đặt quyết định</button></div>
    ${v.choices.length ? H`<ul class="chs">${v.choices.map(choice)}</ul>` : H`<p class="empty">Hồ sơ chưa có gì để thử cho gói này. Thêm đối tác ở <a href="#nang-luc">Năng lực</a> hoặc tự đặt một quyết định.</p>`}
    ${S.ws.mode === 'mau' && H`<p class="fine">Chi phí và số ngày trong bộ mẫu là giả định. Bấm Sửa để thay bằng số của bạn.</p>`}</section>
  <aside class="sum" aria-labelledby="h-sum"><h2 id="h-sum">Cái giá của phương án</h2>
    <dl><div><dt>Chi phí chuẩn bị</dt><dd>${tr(v.cost)}${v.unpriced ? H`<small>còn ${v.unpriced} việc chưa khai</small>` : ''}</dd></div>
    <div class="${v.days > days ? 'late' : ''}"><dt>Việc lâu nhất</dt><dd>${v.days} ngày<small>${v.days > days ? 'không kịp hạn' : v.days ? `còn dư ${days - v.days} ngày` : 'không phải chờ'}</small></dd></div>
    <div><dt>Phần việc công ty giữ</dt><dd>${v.kept == null ? 'chưa rõ' : bn(v.kept) + ' tỷ'}<small>${v.row.share}% giá gói</small></dd></div></dl>
    <label class="left">Còn <input type="number" min="0" max="365" value="${days}" data-left aria-label="Số ngày còn lại tới hạn đóng thầu"> ngày tới hạn đóng thầu</label>
    <div class="shocks"><h2>Thử tình huống xấu</h2>${ok ? H`<p>${held === v.shocks.length ? `Chịu được cả ${held} tình huống.` : H`Chịu được <b>${held}/${v.shocks.length}</b>. Bấm để xem trên hình.`}</p><ul>${v.shocks.map(s => H`<li><button data-shock="${s.id}" aria-pressed="${S.shock === s.id}" class="${s.ok ? 'ok' : 'no'}">${icon(s.ok ? 'pass' : 'fail')}<span>${s.title}${!s.ok && H`<small>${s.case ? s.case + ', ' : ''}hỏng ở ${s.why.map(k => CRIT[k].toLowerCase()).join(', ')}</small>`}</span></button></li>`)}</ul>` : H`<p class="muted">Có kết quả khi phương án đã đủ điều kiện.</p>`}</div></aside></div>
  <div class="next">${v.others.up.length + v.others.down.length > 0 && H`<p>${v.others.up.length > 0 && H`Cùng các quyết định này, <a href="#danh-muc">${v.others.up.length} gói khác</a> cũng thành đủ điều kiện: ${v.others.up.map(c => T(c).short).join(', ')}.`}${v.others.down.length > 0 && ` Mất: ${v.others.down.map(c => T(c).short).join(', ')}.`}</p>`}<div class="acts"><button class="btn" data-act="save" ${attr(!on, 'disabled')}>Lưu phương án</button><a class="btn${ok && on ? '' : ' hot'}" href="#so-sanh">So các cách làm</a><a class="btn${ok && on ? ' hot' : ''}" href="#ke-hoach">Lập kế hoạch</a></div></div>`
}
const low = s => s[0].toLowerCase() + s.slice(1)

/* ---------- so cách làm ---------- */
export const fq = { max_changes: 3, min_share: 50 }
const GOAL = { cheap: ['Ít tốn nhất', o => [o.unpriced, o.cost]], fast: ['Xong sớm nhất', o => [o.days, o.cost]], work: ['Giữ nhiều việc nhất', o => [-o.kept, o.cost]], firm: ['Chịu tình huống xấu tốt nhất', o => [-o.held, o.cost]] }
export const loadPaths = guard(async () => { S.paths = await api('paths/' + encodeURIComponent(S.code), fq); S.sel = null })
const todo = o => o.ids.length ? o.ids.map(i => leverName(i, true) + (o.shares[i] ? `, nhận ${o.shares[i]}%` : '')) : ['Không cần làm gì thêm']
const isNow = o => { const on = S.lab?.on || [], sh = o.ids.filter(i => o.shares[i]); return on.length === o.ids.length && o.ids.every(i => on.includes(i)) && sh.every(i => (S.sc.shares[i] ?? L(i).share) === o.shares[i]) }
function chart(os, sel) {
  const W = 620, HH = 300, x0 = 54, x1 = W - 24, y0 = HH - 46, y1 = 22, maxC = Math.max(...os.map(o => o.cost), 1), of = os[0].of || 1
  const X = c => x0 + (os.length > 1 ? c / maxC : .5) * (x1 - x0 - 30) + 12, Y = v => y0 - v / of * (y0 - y1), groups = [...new Set(os.map(o => o.share))]
  const seen = {}
  return H`<svg class="sc" viewBox="0 0 ${W} ${HH}" role="img" aria-label="Chi phí và sức chịu của ${os.length} cách làm">
    ${Array.from({ length: of + 1 }, (_, i) => H`<path d="M${x0} ${Y(i)}H${x1}" class="g"/><text x="${x0 - 10}" y="${Y(i) + 4}" text-anchor="end">${i}</text>`)}
    <text x="${x0 - 10}" y="12" class="t">Tình huống xấu chịu được, trên ${of}</text><text x="${x1}" y="${HH - 6}" text-anchor="end" class="t">Chi phí chuẩn bị, triệu đồng</text>
    ${[0, .5, 1].map(f => H`<text x="${X(maxC * f)}" y="${y0 + 20}" text-anchor="middle">${Math.round(maxC * f / 1e6).toLocaleString('vi-VN')}</text>`)}
    ${groups.map((g, gi) => { const p = os.filter(o => o.share === g).sort((a, b) => a.cost - b.cost); return H`<polyline points="${p.map(o => X(o.cost) + ',' + Y(o.held)).join(' ')}" class="l l${gi % 3}"/><text x="${X(p.at(-1).cost) - 2}" y="${Y(p.at(-1).held) + (gi % 2 ? 26 : -14)}" text-anchor="end" class="lb">giữ ${g}% việc</text>` })}
    ${os.map((o, i) => { const k = X(o.cost) + '.' + Y(o.held), n = seen[k] = (seen[k] || 0) + 1; return H`<circle cx="${X(o.cost)}" cy="${Y(o.held)}" r="${o === sel ? 10 : 7}" class="p p${groups.indexOf(o.share) % 3}${o === sel ? ' on' : ''}" data-sel="${i}"><title>${todo(o).join(', ')}</title></circle>` })}</svg>`
}
function versus(o, a) {
  if (o === a) return 'Đây là cách ít tốn nhất.'
  const d = [], c = o.cost - a.cost, k = o.kept - a.kept, h = o.held - a.held, n = o.days - a.days
  if (k > 1e7) d.push(`giữ thêm ${bn(k, 2)} tỷ phần việc`); if (h > 0) d.push(`chịu thêm ${h} tình huống xấu`); if (n < 0) d.push(`xong sớm hơn ${-n} ngày`)
  const m = [c > 0 && `tốn thêm ${tr(c)}`, n > 0 && `lâu hơn ${n} ngày`, k < -1e7 && `giảm ${bn(-k, 2)} tỷ phần việc`, h < 0 && `chịu kém ${-h} tình huống`].filter(Boolean)
  return `So với cách ít tốn nhất: ${d.join(', ') || 'không hơn mặt nào'}${m.length ? `. Đổi lại ${m.join(', ')}` : ''}.`
}
export function pathView() {
  if (!S.board.total) return emptyPage('so cách làm')
  const p = S.paths, t = T(S.code)
  const head = (h1, sub) => H`<div class="bar-top"><div>${picker()}${facts(t)}</div></div><div class="title"><div><h1>${h1}</h1><p>${sub}</p></div></div>`
  if (!p) return H`${head('Đang thử các tổ hợp', 'Mỗi tổ hợp được tính lại đủ các điều kiện và các tình huống xấu.')}<p class="loading"></p>`
  const form = H`<form class="sentence" id="find-one">Thử tối đa <input type="number" name="max_changes" min="1" max="4" value="${fq.max_changes}" aria-label="Tối đa số quyết định"> quyết định, công ty giữ ít nhất <input type="number" name="min_share" min="20" max="80" step="5" value="${fq.min_share}" aria-label="Phần trăm công ty giữ khi liên danh">% khi liên danh. <button class="btn small">Tìm lại</button></form>`
  if (!p.options.length) return H`${head(`Chưa có cách nào mở được gói ${t.short}`, `Đã thử ${p.tried} tổ hợp từ các quyết định trong hồ sơ.`)}${form}<div class="blocked"><h2>Vướng ở ${p.blocked.map(k => CRIT[k].toLowerCase()).join(', ') || 'việc phải đạt mọi điều kiện cùng lúc'}</h2><p>${p.blocked.includes('similar') ? 'Không hợp đồng nào của công ty hoặc đối tác đúng loại công trình và đủ quy mô. Cần một đối tác từng làm loại này.' : 'Bổ sung dữ liệu còn trống, thêm đối tác, hoặc tự đặt một quyết định khác.'}</p><div class="acts"><button class="btn" data-open="${t.code}" ${p.blocked[0] ? H`data-crit="${p.blocked[0]}"` : ''}>Xem câu gốc</button><a class="btn hot" href="#nang-luc">Thêm đối tác hoặc dữ liệu</a></div></div>`
  const by = GOAL[S.goal][1], os = [...p.options].sort((a, b) => { const x = by(a), y = by(b); return x[0] - y[0] || x[1] - y[1] }), sel = p.options[S.sel] || os[0], cheap = [...p.options].sort((a, b) => a.unpriced - b.unpriced || a.cost - b.cost)[0]
  return H`${head(p.options.length > 1 ? `${p.options.length} cách đáng cân nhắc cho gói ${t.short}` : `Một cách đáng làm cho gói ${t.short}`, `Từ ${p.tried} tổ hợp đã thử. Cách nào thua cách khác trên mọi mặt đã được bỏ.`)}${form}
  <div class="seg goals" role="group" aria-label="Ưu tiên">${Object.entries(GOAL).map(([k, [n]]) => H`<button data-goal="${k}" aria-pressed="${S.goal === k}">${n}</button>`)}</div>
  <div class="cmp"><section class="pickd"><p class="fine">${sel === os[0] ? GOAL[S.goal][0] : 'Cách đang xem'}</p><ul class="todo-s">${todo(sel).map(x => H`<li>${x}</li>`)}</ul>
    <dl><div><dt>Chi phí</dt><dd>${tr(sel.cost)}${sel.unpriced ? H`<small>${sel.unpriced} việc chưa khai</small>` : ''}</dd></div><div class="${sel.days > left() ? 'late' : ''}"><dt>Thời gian</dt><dd>${sel.days} ngày${sel.days > left() ? H`<small>không kịp hạn</small>` : ''}</dd></div><div><dt>Phần việc giữ</dt><dd>${bn(sel.kept)} tỷ<small>${sel.share}% giá gói</small></dd></div><div><dt>Tình huống xấu chịu được</dt><dd>${sel.held}/${sel.of}</dd></div></dl>
    <p>${versus(sel, cheap)}</p>${sel.held < sel.of && H`<p class="fine">Chưa chịu được: ${sel.shocks.filter(x => !x.ok).map(x => low(x.title)).join('; ')}.</p>`}
    ${isNow(sel) ? H`<a class="btn hot" href="#ke-hoach">Đang dùng. Lập kế hoạch</a>` : H`<button class="btn hot" data-take="${p.options.indexOf(sel)}">Dùng cách này</button>`}</section>
  <section class="cmp-c">${p.options.length > 1 ? chart(p.options, sel) : H`<p class="muted">Chỉ một cách còn lại sau khi so, nên không có gì phải đánh đổi.</p>`}</section></div>
  ${p.options.length > 1 && H`<div class="sheet"><table class="opts"><thead><tr><th>Cách làm</th><th class="num">Chi phí</th><th class="num">Thời gian</th><th class="num">Phần việc giữ</th><th>Tình huống xấu</th><th></th></tr></thead><tbody>${os.map(o => H`<tr class="${o === sel ? 'cur' : ''}"><td>${todo(o).join(' + ')}</td><td class="num">${tr(o.cost)}</td><td class="num">${o.days} ngày</td><td class="num">${bn(o.kept)} tỷ <small>${o.share}%</small></td><td><span class="pips" role="img" aria-label="Chịu được ${o.held} trên ${o.of}">${o.shocks.map(x => H`<i class="${x.ok ? 'pass' : 'fail'}" title="${x.title}: ${x.ok ? 'chịu được' : 'không chịu được'}"></i>`)}</span> ${o.held}/${o.of}</td><td class="num"><button class="btn small" data-sel="${p.options.indexOf(o)}" aria-label="Xem cách ${todo(o).join(', ')}">Xem</button></td></tr>`)}</tbody></table></div>`}`
}
