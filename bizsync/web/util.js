// Công cụ chung: tạo HTML an toàn, định dạng số, gọi API, thông báo và hộp thoại.
export const $ = (s, r = document) => r.querySelector(s), $$ = (s, r = document) => [...r.querySelectorAll(s)]
export const esc = s => String(s ?? '').replace(/[&<>"']/g, c => `&#${c.charCodeAt(0)};`)
export const raw = s => ({ raw: s })
const put1 = v => Array.isArray(v) ? v.map(put1).join('') : v && v.raw !== undefined ? v.raw : v === false || v == null ? '' : esc(v)
export const put = put1
export const h = (s, ...v) => s.reduce((a, x, i) => a + x + (i < v.length ? put1(v[i]) : ''), '')
export const H = (s, ...v) => raw(h(s, ...v))
export const attr = (on, name) => raw(on ? name : '')

const ICON = {
  pass: 'M3.500 8.500l3 3 6-7', fail: 'M4.500 4.500l7 7M11.500 4.500l-7 7', unknown: 'M5.500 6a2.500 2.500 0 1 1 3.400 2.300c-.6.300-.9.700-.9 1.400M8 12.200v.1',
  won: 'M4 14V2.500h7.500l-1.500 3 1.500 3H4', plus: 'M8 3v10M3 8h10', next: 'M3 8h10M9 4l4 4-4 4', undo: 'M6 3L3 6l3 3M3 6h6a4 4 0 0 1 0 8H7', down: 'M4 6l4 4 4-4', bolt: 'M9 2L4 9h4l-1 5 5-7H8z', file: 'M4 2h5l3 3v9H4zM9 2v3h3', bin: 'M3 4h10M6 4V2.500h4V4M4.500 4l.5 9.500h6l.5-9.500',
}
export const icon = k => raw(`<svg class="ic" viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.900" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="${ICON[k]}"/></svg>`)

export const CRIT = { revenue: 'Doanh thu', finance: 'Tài chính', similar: 'Hợp đồng tương tự', staff: 'Nhân sự', legal: 'Tư cách' }
export const WORD = { pass: 'Đạt', fail: 'Thiếu', unknown: 'Chưa rõ' }
export const KIND = { road: 'Giao thông', civil: 'Dân dụng', infra: 'Hạ tầng kỹ thuật', it: 'Công nghệ thông tin', other: 'Chưa xếp loại' }
export const FIELD = { works: 'Xây lắp', goods: 'Hàng hoá', service: 'Dịch vụ', other: 'Khác' }
export const ROLE = { manager: 'Chỉ huy trưởng', tech: 'Kỹ thuật', safety: 'An toàn' }
export const RN = { revenue: 'Doanh thu bình quân', finance: 'Nguồn lực tài chính', similar: 'Hợp đồng tương tự', staff: 'Nhân sự chủ chốt', net_worth: 'Tài sản ròng', history: 'Hợp đồng không hoàn thành', tax: 'Nghĩa vụ thuế', warranty: 'Bảo hành' }
export const bn = (v, d = 1) => v == null ? '?' : (v / 1e9).toLocaleString('vi-VN', { minimumFractionDigits: d, maximumFractionDigits: d })
export const tr = v => v == null ? 'chưa khai' : v ? Math.round(v / 1e6).toLocaleString('vi-VN') + ' triệu' : '0 đồng'
export const vnd = v => v == null ? '' : Number(v).toLocaleString('vi-VN')
export const unvnd = s => { const n = String(s).replace(/\D/g, ''); return n ? Number(n) : null }
export const day = s => s ? s.split('-').reverse().join('/') : 'chưa rõ'
export const same = (a, b) => JSON.stringify(a) === JSON.stringify(b)

export async function api(path, body, method) {
  const o = body instanceof FormData ? { method: 'POST', body } : body !== undefined ? { method: method || 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify(body) } : { method: method || 'GET' }
  let r
  try { r = await fetch('/api/' + path, o) } catch { throw Error('Không kết nối được máy chủ BizSync. Kiểm tra cửa sổ đang chạy ứng dụng rồi thử lại.') }
  if (!r.ok) { const d = (await r.json().catch(() => ({}))).detail; throw Error(typeof d === 'string' ? d : 'Dữ liệu gửi lên không hợp lệ') }
  return r.headers.get('content-type').includes('json') ? r.json() : r.blob()
}

let tt
export function toast(s) { const t = $('#toast'); t.textContent = s; t.classList.add('on'); clearTimeout(tt); tt = setTimeout(() => t.classList.remove('on'), 3600) }
export const guard = f => async (...a) => { try { return await f(...a) } catch (e) { toast(e.message) } }

/** Hộp thoại thay cho confirm và prompt của trình duyệt. Trả về dữ liệu form, hoặc null khi huỷ. */
export function ask({ title, text, body, ok = 'Đồng ý', danger }) {
  const d = $('#dialog')
  d.innerHTML = h`<form method="dialog"><h2 id="dlg-t">${title}</h2>${text && H`<p>${text}</p>`}${body}<div class="acts end"><button class="btn" value="" formnovalidate>Huỷ</button><button class="btn ${danger ? 'danger' : 'main'}" value="ok">${ok}</button></div></form>`
  d.returnValue = ''; d.showModal(); $('input:not([type=checkbox])', d)?.select()
  return new Promise(res => { d.onclose = () => res(d.returnValue === 'ok' ? Object.fromEntries(new FormData($('form', d))) : null) })
}
