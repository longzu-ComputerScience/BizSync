// Trạng thái dùng chung giữa các màn. Mọi con số và kết luận lấy từ engine qua API, giao diện không tự tính điều kiện.
import { api, guard, same } from './util.js'

export const S = { ws: null, board: null, prev: null, sc: null, past: [], reply: '', found: null, cols: null, plan: null, draft: null, adding: false, how: 'file', samples: null, story: null, view: 'the', filter: 'all', bits: '0000', code: null, lab: null, paths: null, goal: 'cheap', sel: null, shock: null, days: {} }
export const blank = () => ({ levers: [], shares: {}, credits: [], wins: [] })
export const T = c => S.ws.tenders.find(t => t.code === c)
export const L = i => S.ws.levers.find(l => l.id === i)
export const P = i => S.ws.partners.find(p => p.id === i)
export const live = { render() {} }
const key = () => 'bizsync.kich-ban.' + S.ws.mode
const store = () => localStorage.setItem(key(), JSON.stringify({ ...S.sc, code: S.code, days: S.days }))
/** Số ngày tới hạn đóng thầu: người dùng nhập, không thì lấy ngày đóng thật, gói đã đóng thì giả định 20 ngày. */
export const left = (c = S.code) => { if (S.days[c] != null) return S.days[c]; const d = T(c)?.closing, n = d ? Math.ceil((new Date(d) - Date.now()) / 864e5) : 0; return n > 0 ? n : 20 }
export const setLeft = n => { S.days = { ...S.days, [S.code]: n }; store() }

const both = sc => Promise.all([api('board', sc), S.code ? api('lab/' + encodeURIComponent(S.code), sc) : null])
export async function refresh() { [S.board, S.lab] = await both(S.sc); store() }
export async function choose(code) { S.code = code; S.shock = S.paths = S.plan = null; S.lab = await api('lab/' + encodeURIComponent(code), S.sc); store() }
export async function reload() {
  S.ws = await api('workspace')
  let old = blank(); try { old = { ...old, ...JSON.parse(localStorage.getItem(key())) } } catch { /* kịch bản cũ hỏng thì bắt đầu lại */ }
  const ok = c => S.ws.tenders.some(t => t.code === c && t.approved)
  S.days = old.days || {}
  const open = S.ws.tenders.filter(t => t.approved)
  S.code = ok(old.code) ? old.code : S.ws.mode === 'mau' && ok('IB2600617043-00') ? 'IB2600617043-00' : open[0]?.code ?? null
  S.sc = { shares: old.shares, levers: old.levers.filter(L), credits: old.credits.filter(ok), wins: old.wins.filter(ok) }
  S.found = S.cols = S.plan = S.prev = S.paths = S.shock = null; S.past = []; await refresh()
}
let seq = 0, want = null
/** Kịch bản mới nhất người dùng đã bấm, kể cả khi máy chủ chưa trả lời xong. */
export const now = () => want ?? S.sc
export const change = guard(async (next, keep) => {
  const n = ++seq
  if (same(next, S.sc)) { want = null; return }
  want = next
  const was = S.board, [b, lab] = await both(next).catch(e => { if (n === seq) want = null; throw e })
  if (n !== seq) return
  want = null
  S.past.push(S.sc); S.sc = next; if (!keep) S.reply = ''
  S.prev = was; S.board = b; S.lab = lab; if (S.shock && !lab?.shocks.some(x => x.id === S.shock)) S.shock = null; store(); live.render()
})
export const undo = guard(async () => { if (!S.past.length) return; const s = S.past.pop(); await change(s); S.past.pop() })
export const toggle = (k, id, on) => { const s = now(); return { ...s, [k]: on ? [...s[k].filter(x => x !== id), id] : s[k].filter(x => x !== id) } }
export const via = r => r.partner ? `Liên danh ${P(r.partner)?.name ?? r.partner}, công ty nhận ${r.share}%` : 'Dự độc lập'
export const leverName = x => x.startsWith('credit:') ? 'Xin cam kết tín dụng' : L(x)?.title || x
