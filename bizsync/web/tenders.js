// Màn Gói thầu: danh sách, đọc hồ sơ mời thầu, duyệt cạnh văn bản gốc.
import { $, $$, attr, bn, day, FIELD, H, icon, KIND, raw, RN, vnd } from './util.js'
import { S, T } from './state.js'
import { status } from './mang.js'

const MONEY = ['revenue', 'finance', 'similar']
export function tenderView() {
  if (S.draft) return reviewView()
  const ts = S.ws.tenders, row = t => S.board.rows.find(r => r.code === t.code), open = S.adding || !ts.length
  return H`<div class="title"><div><h1>${ts.length ? `${ts.length} gói thầu đang theo` : 'Thêm gói thầu đầu tiên'}</h1><p>${ts.length ? 'Chỉ gói đã duyệt điều kiện mới vào phép tính.' : 'BizSync đọc điều kiện năng lực, bạn đối chiếu với câu gốc rồi duyệt.'}</p></div>${!open && H`<button class="btn main" data-act="add">${icon('plus')}Thêm gói</button>`}</div>
  ${open && addPanel(ts.length)}
  ${ts.length > 0 && H`<div class="sheet"><table class="tds"><thead><tr><th>Gói</th><th>Loại</th><th class="num">Giá gói</th><th>Đóng thầu</th><th>Với năng lực hiện tại</th><th></th><th></th></tr></thead><tbody>${ts.map(t => { const r = row(t); return H`<tr><td><button class="pk" data-open="${t.code}"><b>${t.short}</b><small>${t.code}</small></button></td><td>${FIELD[t.field]}</td><td class="num">${t.price ? bn(t.price, 2) + ' tỷ' : 'chưa rõ'}</td><td>${day(t.closing)}</td><td>${r && status({ ...r, status: r.base, won: false, refused: false, planned: false, broken_by: [] })}</td><td>${r && H`<button class="btn small" data-try="${t.code}">Thử</button>`}</td><td class="num">${t.url && H`<a href="${t.url}" target="_blank" rel="noopener">Nguồn</a>`}<button class="x-btn small" data-del="${t.code}" aria-label="Bỏ gói ${t.short}">×</button></td></tr>` })}</tbody></table></div>`}`
}
const HOW = { file: 'Tải file', text: 'Dán văn bản', sample: 'Bản trích có sẵn' }
function addPanel(can) {
  return H`<section class="panel" id="add"><div class="row"><div class="seg" role="group" aria-label="Cách nhập">${Object.entries(HOW).map(([k, n]) => H`<button data-how="${k}" aria-pressed="${S.how === k}">${n}</button>`)}</div>${can > 0 && H`<button class="link" data-act="add">Đóng</button>`}</div>
  ${S.how === 'sample' ? H`<p class="muted">Tám gói công khai chưa có trong danh mục. Dùng để thử khâu đọc khi chưa có hồ sơ trong tay.</p><div class="samples">${(S.samples || []).map(s => H`<button data-sample="${s.code}" ${attr(!!T(s.code), 'disabled')}><b>${s.short}</b><span>${FIELD[s.field]}, ${bn(s.price)} tỷ${T(s.code) ? ', đã thêm' : ''}</span></button>`)}</div>`
  : H`<form id="read">${S.how === 'file' ? H`<label class="drop"><input type="file" name="file" accept=".pdf,.txt" aria-label="Chọn file hồ sơ mời thầu"><b>Chọn hoặc thả file PDF vào đây</b><span id="fname">PDF có lớp chữ hoặc file .txt, tối đa 20 MB. File quét ảnh chưa đọc được.</span></label>` : H`<textarea name="text" aria-label="Văn bản hồ sơ mời thầu" placeholder="Dán phần tiêu chuẩn đánh giá về năng lực và kinh nghiệm"></textarea>`}
    <div class="row"><label class="inline">Đường dẫn nguồn, nếu có<input name="url" placeholder="https://"></label><button class="btn main">Đọc điều kiện</button></div></form>`}<div id="rerr"></div><p class="fine">Bộ đọc đang dùng: ${S.ws.llm ? 'mô hình ngôn ngữ, có kiểm câu trích' : 'quy tắc theo biểu mẫu Bộ Tài chính'}.</p></section>`
}
function reviewView() {
  const t = S.draft.tender, bad = t.requirements.flatMap(r => r.checks).filter(c => !c.ok).length + t.unread.length, hot = new Map(t.requirements.filter(r => r.source.line).map((r, i) => [r.source.line, t.requirements.indexOf(r)]))
  t.requirements.forEach((r, i) => r.type === 'staff' && r.positions.forEach(p => p.source.line && hot.set(p.source.line, i)))
  const lines = S.draft.text.replace(/\r/g, '').split('\n')
  return H`<div class="title"><div><h1>Đối chiếu trước khi duyệt</h1><p>${bad ? `${bad} chỗ cần bạn xem lại.` : 'Các phép kiểm đều qua.'} Bấm một tiêu chí để tới câu gốc bên trái.</p></div><div class="acts"><button class="btn" data-act="drop-draft">Bỏ</button><button class="btn main" data-act="approve">Duyệt và đưa vào danh mục</button></div></div><div id="aerr"></div>
  ${t.unread.length > 0 && H`<p class="warn">Văn bản có nhắc tới ${t.unread.map(k => RN[k].toLowerCase()).join(', ')} nhưng bộ đọc không lấy được ngưỡng. Gói sẽ ở trạng thái chưa rõ cho tới khi bổ sung. <button class="link" data-act="fill">Nhập tay</button></p>`}
  <div class="rv"><div class="doc" id="doc" tabindex="0" aria-label="Văn bản đã đọc">${lines.map((l, i) => H`<p id="ln-${i + 1}" ${raw(hot.has(i + 1) ? 'class="hit"' : '')}>${l || raw('&nbsp;')}</p>`)}</div>
  <div class="reqs" id="review"><div class="rq"><h3>Gói thầu</h3><div class="fields"><label>Tên gọi<input data-t="short" value="${t.short}"></label><label>Mã gói<input data-t="code" value="${t.code}"></label><label>Giá gói (đồng)<input data-t="price" data-as="money" class="num" value="${vnd(t.price)}"></label><label>Thực hiện (tháng)<input data-t="months" type="number" step="any" class="num" value="${t.months ?? ''}"></label></div></div>
  ${t.requirements.map((r, i) => H`<div class="rq${r.checks.some(c => !c.ok) ? ' ask' : ''}" data-line="${r.source.line ?? ''}" data-i="${i}"><div class="row"><h3>${RN[r.type]}</h3>${r.source.line && H`<button class="link" data-goto="${r.source.line}">${r.source.page ? `Trang ${r.source.page}, dòng ${r.source.line}` : `Dòng ${r.source.line}`}</button>`}</div>
    ${MONEY.includes(r.type) && H`<div class="fields"><label>Ngưỡng (đồng)<input data-r="${i}" data-k="value" data-as="money" class="num" value="${vnd(r.value)}"></label>${r.type === 'similar' && H`<label>Loại<select data-r="${i}" data-k="kind">${Object.entries(KIND).map(([k, n]) => H`<option value="${k}" ${attr(k === (r.kind || 'other'), 'selected')}>${n}</option>`)}</select></label>`}</div>`}
    ${r.type === 'staff' && H`<ul class="crew-l">${r.positions.map(p => H`<li>${p.title.slice(0, 70)}: ${p.count} người, ${p.min_years ?? '?'} năm</li>`)}</ul>`}
    ${r.checks.map(k => H`<p class="chk ${k.ok ? 'ok' : 'no'}">${icon(k.ok ? 'pass' : 'unknown')}${k.text}</p>`)}</div>`)}</div></div>`
}
export function goto(line) {
  const p = $('#ln-' + line), d = $('#doc'); if (!p) return
  $$('.on', d).forEach(x => x.classList.remove('on')); p.classList.add('on'); d.scrollTo({ top: p.offsetTop - d.offsetTop - 60, behavior: matchMedia('(prefers-reduced-motion:reduce)').matches ? 'auto' : 'smooth' })
}
