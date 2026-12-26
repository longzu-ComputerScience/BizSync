// Trang giới thiệu. Người xem tự bật quyết định trên một gói thật. Mọi trạng thái do engine tính sẵn, xem /api/story.
import { bn, H, icon } from './util.js'
import { S } from './state.js'
import { legend, meter, passed } from './vach.js'

export const BITS = [['Liên danh, công ty nhận 60%', ''], ['Bổ sung biên bản nghiệm thu', ''], ['Xin cam kết tín dụng', '']]
const say = (s, bits) => {
  const [n, all] = passed(s.cells), shock = bits[3] === '1'
  if (s.status === 'pass') return shock ? 'Vẫn đủ điều kiện, kể cả khi nguồn lực bị tính thấp hơn 15%.' : bits === '1100' ? 'Đủ cả năm điều kiện. Giờ thử xem phương án có chịu được tình huống xấu.' : 'Đủ cả năm điều kiện.'
  if (shock && bits.startsWith('11')) return 'Nguồn lực bị tính thấp hơn 15% là hỏng phần tài chính. Thử xin cam kết tín dụng.'
  if (bits === '1000') return 'Doanh thu và tài chính đã qua vạch. Còn một hợp đồng thiếu biên bản nghiệm thu.'
  return bits === '0000' ? `Hôm nay công ty mẫu còn thiếu ${all - n} trong ${all} điều kiện. Bật thử một quyết định.` : `Đạt ${n} trong ${all} điều kiện.`
}
export function heroHtml() {
  const st = S.story, s = st.states[S.bits], base = st.states['0000'], [n, all] = passed(s.cells)
  return H`<div class="hero-res ${s.status}"><p class="hero-n"><b>${n}</b>/${all}</p><p><strong>${{ pass: 'Đủ điều kiện dự gói', fail: 'Chưa đủ điều kiện', unknown: 'Chưa đủ căn cứ' }[s.status]} ${s.status === 'pass' ? st.short : ''}</strong><span role="status">${say(s, S.bits)}</span></p></div>
  ${meter(s.cells, base.cells, { X: 64 })}
  <div class="hero-try"><div role="group" aria-label="Quyết định để thử"><span>Thử quyết định</span>${BITS.map(([t], i) => H`<button class="tg" data-bit="${i}" aria-pressed="${S.bits[i] === '1'}">${icon(S.bits[i] === '1' ? 'pass' : 'plus')}${t}</button>`)}</div>
  <div role="group" aria-label="Tình huống xấu"><span>Thử tình huống xấu</span><button class="tg shock" data-bit="3" aria-pressed="${S.bits[3] === '1'}">${icon(S.bits[3] === '1' ? 'pass' : 'bolt')}Nguồn lực bị tính thấp hơn 15%</button></div></div>`
}
const quoted = st => {
  const q = st.quote.quote, num = st.need.toLocaleString('vi-VN'), i = q.indexOf(num)
  return i < 0 ? H`${q.slice(0, 260)}` : H`${i > 150 ? '...' : ''}${q.slice(Math.max(0, i - 150), i)}<mark>${num}</mark>${q.slice(i + num.length, i + num.length + 90)}...`
}
export function landingView() {
  const st = S.story, o = st.options, a = o[0], b = o.find(x => x.kept > a.kept) || o[1], c = o.filter(x => x.kept === b.kept).sort((x, y) => y.held - x.held)[0]
  const own = S.ws.has_own
  return H`<section class="hero"><div class="hero-in"><div class="hero-t"><h1>Thử trước,<br>rồi hãy dự thầu.</h1><p>Đặt năng lực công ty cạnh điều kiện của gói thầu. Thử liên danh, bổ sung chứng từ, thêm vốn, thuê người, rồi xem cách nào đáng làm.</p>
    <div class="acts"><button class="btn hot" data-act="demo-go">Mở phòng thử${icon('next')}</button><button class="btn" data-act="${own ? 'to-own' : 'new'}">${own ? 'Mở hồ sơ của tôi' : 'Dùng hồ sơ công ty tôi'}</button></div></div>
    <div id="hero">${heroHtml()}</div>
    <p class="hero-f">Gói ${st.short}, ${bn(st.price, 2)} tỷ, điều kiện trích từ <a href="${st.url}" target="_blank" rel="noopener">hồ sơ mời thầu công khai</a>. Công ty và đối tác là giả lập.</p></div></section>
  <section class="land lost"><div><h2>Hồ sơ hỏng từ trước khi nộp</h2><p>Ở Đà Nẵng, một liên danh dự gói 8,028 tỷ bị loại vì một thành viên có tài sản ròng âm 18,919 tỷ. Tài sản ròng nằm trong báo cáo tài chính, kiểm được trước khi ký liên danh.</p><p class="fine">Nguồn: <a href="https://baodauthau.vn/muon-kieu-tu-truot-cua-nha-thau-post202678.html" target="_blank" rel="noopener">Báo Đấu thầu, 14/7/2026</a></p></div>
    <div class="cost" role="img" aria-label="Phần thiếu phát hiện càng muộn thì càng ít cách sửa"><ol><li><b>Đọc hồ sơ</b><span>còn mọi cách</span></li><li><b>Ký liên danh</b><span>còn vài cách</span></li><li><b>Lập hồ sơ</b><span>sửa rất tốn</span></li><li><b>Mở thầu</b><span>hết cách</span></li></ol></div></section>
  <section class="land"><h2>Từ một câu trong hồ sơ tới một quyết định</h2><ol class="how">
    <li><h3>Đọc điều kiện, giữ câu gốc</h3><blockquote>${quoted(st)}</blockquote><p>Mỗi ngưỡng gắn với câu nguyên văn. Bạn đối chiếu rồi mới duyệt.</p></li>
    <li><h3>Thử quyết định trên mô hình</h3><div class="mini" aria-hidden="true"><i class="co" style="width:38%"></i><i class="them" style="width:34%"></i><u></u></div><p>Kết quả do công thức trong mẫu hồ sơ của Bộ Tài chính tính ra. Thiếu dữ liệu thì ghi "chưa rõ".</p></li>
    <li><h3>So các cách làm</h3><table class="mini-t"><thead><tr><th>Công ty giữ</th><th>Chi phí</th><th>Chịu được</th></tr></thead><tbody>${[a, b, c].filter((x, i, xs) => xs.indexOf(x) === i).map(x => H`<tr><td>${x.share}%</td><td>${Math.round(x.cost / 1e6)} triệu</td><td>${x.held}/${x.of} tình huống</td></tr>`)}</tbody></table><p>${st.tried} tổ hợp cho gói ${st.short}. Chỉ giữ những cách có điểm mạnh riêng. Chi phí là giả định của bộ mẫu.</p></li>
    <li><h3>Mang kế hoạch đi làm</h3><p>Việc bắt buộc, việc dự phòng, hạn từng việc và giấy tờ cần chuẩn bị, xuất ra Word.</p><button class="btn hot" data-act="demo-go">Thử với gói ${st.short}${icon('next')}</button></li></ol></section>
  <section class="land edge"><p><b>Đủ điều kiện không có nghĩa là trúng thầu.</b> BizSync không đoán xác suất thắng và không thay người kết luận pháp lý. Thiết bị, bằng cấp, đề xuất kỹ thuật và giá chào vẫn do người xét.</p></section>`
}
