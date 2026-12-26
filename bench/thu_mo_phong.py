"""Phép thử ban đầu của BizSync: ba câu hỏi phải trả lời trước khi xây PoC.

THẬT      : giá gói, mức tối thiểu của hợp đồng tương tự (goi_thau_that.csv, báo trích từ E-HSMT).
SUY RA    : doanh thu = 1,5 x giá/1,08; nguồn lực tài chính = 30% giá (công thức mẫu cho hợp đồng dưới 12 tháng).
GIẢ LẬP   : doanh nghiệp, đòn bẩy, chi phí đòn bẩy (đơn vị quy ước), thời gian thực hiện 8 tháng.
Chạy      : python bench/thu_mo_phong.py   (vài giây)
"""
import csv, itertools, pathlib, statistics as st
import numpy as np

D = pathlib.Path(__file__).parent
G = [r for r in csv.DictReader(open(D / "goi_thau_that.csv", encoding="utf-8-sig"))]
for r in G:
    r["gia"], r["min"] = int(r["gia_goi_vnd"]) / 1e9, int(r["muc_toi_thieu_vnd"]) / 1e9
    assert 0 < r["min"] <= r["gia"], r
H = [r for r in G if r["loai_yeu_cau"] == "HDTT"]
NGANH = sorted({r["nhom_nganh_tu_gan"] for r in H})


def q1():
    print("\nQ1. Có suy được yêu cầu từ tỷ lệ thường gặp 50% không? (dữ liệu thật)")
    t = [r["min"] / r["gia"] for r in H]
    for a, b in [(0, .48), (.48, .535), (.535, .68), (.68, .72), (.72, 1.01)]:
        print(f"  tỷ lệ {a:.2f}-{b:.2f}: {sum(a <= x < b for x in t):2d}/{len(t)} gói")
    for n in NGANH:
        v = [r["min"] / r["gia"] for r in H if r["nhom_nganh_tu_gan"] == n]
        print(f"  {n:20s} n={len(v):2d}  trung vị {st.median(v):.2f}  từ {min(v):.2f} đến {max(v):.2f}")
    sai = sum(r["min"] > .535 * r["gia"] for r in H)
    print(f"  Nếu đoán 50%: thấp hơn yêu cầu thật ở {sai}/{len(H)} gói (dễ báo ĐẠT sai)")
    p = 13_574_042_500
    print("  Đối chiếu IB2600545107-00: 1,5 x giá =", f"{1.5*p:,.0f}", "(công bố 20,361,063,750);",
          "50% giá =", f"{.5*p:,.0f}", "(công bố 6,787,021,250)")


def cong_ty(rng):
    """Một doanh nghiệp giả lập làm chính 1-2 ngành, có 10 đòn bẩy."""
    chinh = rng.choice(NGANH, size=rng.integers(1, 3), replace=False)
    hd = {n: (rng.uniform(.8, 6) if n in chinh else 0.) for n in NGANH}
    dt = rng.uniform(6, 25)
    don = []
    for n in rng.choice(NGANH, 3, replace=False):          # hoàn thiện chứng từ hợp đồng cũ
        don.append(("chung_tu", n, rng.uniform(1, 8), 0., rng.uniform(1, 3)))
    for n in rng.choice(NGANH, 5):                         # liên danh theo ngành
        don.append(("lien_danh", n, rng.uniform(2, 15), rng.uniform(5, 30), rng.uniform(4, 10)))
    for _ in range(2):                                     # đối tác chỉ bù doanh thu
        don.append(("bu_doanh_thu", None, 0., rng.uniform(5, 20), rng.uniform(3, 7)))
    return hd, dt, don


def mo(P, hd, dt, chon):
    dt2 = dt + sum(d[3] for d in chon)
    h2 = dict(hd)
    for d in chon:
        if d[1]:
            h2[d[1]] = max(h2[d[1]], d[2])
    return [i for i, r in enumerate(P) if h2[r["nhom_nganh_tu_gan"]] >= r["min"] and dt2 >= 1.5 * r["gia"] / 1.08]


def q2(so=300, ngan_sach=12, moi=16):
    print(f"\nQ2. Chọn đòn bẩy trên {so} doanh nghiệp giả lập, mỗi lần {moi} gói thật, ngân sách {ngan_sach}")
    rng = np.random.default_rng(2026)
    kq = {k: [] for k in ("chua_lam_gi", "va_tung_goi", "tham_lam", "toi_uu")}
    for _ in range(so):
        P = [H[i] for i in rng.choice(len(H), moi, replace=False)]
        hd, dt, don = cong_ty(rng)
        tap = [(sum(don[i][4] for i in c), c) for k in range(len(don) + 1) for c in itertools.combinations(range(len(don)), k)]
        tap = [(c, s, set(mo(P, hd, dt, [don[i] for i in s]))) for c, s in tap if c <= ngan_sach]
        goc = tap[0][2]
        kq["chua_lam_gi"].append(len(goc))
        kq["toi_uu"].append(max(len(x[2]) for x in tap))
        co, chi = set(), 0.                                # vá từng gói, gói lớn trước
        for g in sorted(range(moi), key=lambda i: -P[i]["gia"]):
            if g in mo(P, hd, dt, [don[i] for i in co]):
                continue
            re = min((x for x in tap if g in x[2]), default=None, key=lambda x: x[0])
            if re:
                them = sum(don[i][4] for i in set(re[1]) - co)
                if chi + them <= ngan_sach:
                    co |= set(re[1]); chi += them
        kq["va_tung_goi"].append(len(mo(P, hd, dt, [don[i] for i in co])))
        co, chi = [], 0.                                   # tham lam: số gói mở thêm / chi phí
        while True:
            nay = len(mo(P, hd, dt, [don[i] for i in co]))
            uv = [((len(mo(P, hd, dt, [don[j] for j in co + [i]])) - nay) / don[i][4], i)
                  for i in range(len(don)) if i not in co and chi + don[i][4] <= ngan_sach]
            if not uv or max(uv)[0] <= 0:
                break
            co.append(max(uv)[1]); chi += don[co[-1]][4]
        kq["tham_lam"].append(len(mo(P, hd, dt, [don[i] for i in co])))
    for k, v in kq.items():
        print(f"  {k:12s} trung bình {np.mean(v):.2f} gói đủ điều kiện/{moi}")
    o, a, b = (np.array(kq[k]) for k in ("toi_uu", "va_tung_goi", "tham_lam"))
    print(f"  tối ưu hơn vá từng gói ở {np.mean(o > a):.0%} trường hợp; hơn tham lam ở {np.mean(o > b):.0%}")


def q3(so=2000, thang=8):
    print(f"\nQ3. Từng gói xây lắp đều ĐẠT nguồn lực tài chính, thắng dồn thì sao? ({so} doanh nghiệp giả lập, {thang} tháng)")
    X = [r["gia"] for r in G if r["nhom_nganh_tu_gan"] == "xay_lap"]
    print(f"  {len(X)} gói xây lắp thật; còn lại = tổng nguồn lực - cộng(giá gói đã trúng/số tháng); cần 30% giá gói kế tiếp")
    for he in (.3, .4, .6, 1.0):
        rng = np.random.default_rng(7)
        cap = hong = 0; duoc = []
        for _ in range(so):
            P = rng.choice(X, 4, replace=False)
            tnl = he * P.max() * rng.uniform(1, 1.3)       # chọn sao cho mọi gói đều ĐẠT khi xét riêng
            cap += 1
            hong += tnl - P[0] / thang < .3 * P[1]         # trúng gói 0 rồi xét gói 1
            duoc.append(max(len(o) for k in range(5) for o in itertools.permutations(range(4), k)
                            if all(tnl - sum(P[list(o[:m])]) / thang >= .3 * P[o[m]] for m in range(k))))
        print(f"  tổng nguồn lực {he:.0%}-{he*1.3:.0%} giá gói lớn nhất: gói thứ hai hỏng {hong/cap:.0%}; "
              f"không thể nhận đủ cả 4 gói {np.mean(np.array(duoc) < 4):.0%}; nhận được tối đa trung bình {np.mean(duoc):.2f}/4")


if __name__ == "__main__":
    q1(); q2(); q3()
