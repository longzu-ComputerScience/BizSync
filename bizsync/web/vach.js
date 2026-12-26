// Hình chung của BizSync: vạch yêu cầu. Mực là năng lực đang có, cam là phần quyết định thêm vào, sọc là phần còn thiếu.
import { bn, CRIT, H, icon } from './util.js'


const val = (v, u) => u === 'vnd' ? `${bn(v)} tỷ` : v
const UNIT = { person: 'người', item: 'mục' }
/** Một tiêu chí so với vạch. cells: đang xét, base: hiện trạng, X: vị trí vạch theo % bề rộng. */
function row(k, c, b, X, tag) {
  const max = 100 / X, r = v => Math.max(0, Math.min(max, c.need ? v / c.need : 0)), have = c.have ?? 0, was = b?.have ?? 0
  const known = c.need != null && c.have != null, ink = Math.min(r(have), r(was)), add = Math.max(0, r(have) - ink), lost = Math.max(0, r(was) - r(have)), full = c.credit ? 1 : r(have)
  const add2 = c.credit ? Math.max(0, 1 - ink) : add, gap = Math.max(0, 1 - Math.max(full, ink + add2)), w = v => (v * X).toFixed(2) + '%'
  const same = c.unit !== 'vnd' && c.status === 'pass', word = { pass: 'Đạt', fail: 'Thiếu', unknown: 'Chưa rõ' }[c.status]
  const text = !known ? 'Chưa đủ dữ liệu' : c.credit ? 'Cam kết tín dụng' : c.unit === 'vnd' ? val(have, 'vnd') : `${have} ${UNIT[c.unit] || ''}`
  const need = c.need == null ? 'Văn bản không nêu' : `cần ${val(c.need, c.unit)}`
  return H`<${tag === 'button' ? 'button' : 'div'} class="vr ${c.status}" ${tag === 'button' ? H`data-crit-open="${k}"` : ''}><span class="vr-l"><b>${CRIT[k]}</b><span class="vr-v">${text}</span></span>
    <span class="vr-t" aria-hidden="true"><i class="co" style="width:${w(ink)}"></i><i class="them" style="left:${w(ink)};width:${w(add2)}"></i>${lost > .01 && H`<i class="mat" style="left:${w(r(have))};width:${w(lost)}"></i>`}<i class="thieu" style="left:${w(ink + add2)};width:${w(gap)}"></i></span>
    <span class="vr-r"><span class="st ${c.status}">${icon(c.status)}${word}</span><small>${need}</small></span></${tag === 'button' ? 'button' : 'div'}>`
}
export function meter(cells, base, { tag = 'div', X = 64, label = 'Mức gói yêu cầu' } = {}) {
  const ks = Object.keys(CRIT).filter(k => cells[k])
  return H`<div class="vach" style="--x:${X}%"><span class="vach-line" aria-hidden="true"><em>${label}</em></span>${ks.map(k => row(k, cells[k], base?.[k], X, tag))}</div>`
}
/** Đếm điều kiện đạt trên tổng số. */
export const passed = cells => { const v = Object.values(cells); return [v.filter(c => c.status === 'pass').length, v.length] }
export const legend = () => H`<p class="key"><span><i class="co"></i>Đang có</span><span><i class="them"></i>Quyết định thêm vào</span><span><i class="thieu"></i>Còn thiếu</span></p>`
