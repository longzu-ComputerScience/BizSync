"""Ví dụ trong README và ảnh workflow. Giá gói và mức hợp đồng tương tự là thật (goi_thau_that.csv).
Doanh nghiệp M, đối tác, chứng từ, nguồn lực và thời gian 8 tháng là GIẢ LẬP.
Doanh thu và nguồn lực tài chính của gói được suy từ công thức mẫu, chưa đối chiếu từng E-HSMT."""
import csv, itertools, pathlib
R = list(csv.DictReader(open(pathlib.Path(__file__).parent / "goi_thau_that.csv", encoding="utf-8-sig")))
CHON = {"A": (19, "dan_dung"), "B": (40, "dan_dung"), "C": (48, "dien"), "D": (45, "dan_dung"), "E": (43, "camera"), "F": (1, "co_dien")}
XL = "ABCD"                                                # chỉ gói xây lắp có yêu cầu nguồn lực tài chính
P = {}
for k, (i, n) in CHON.items():
    g, m = int(R[i]["gia_goi_vnd"]) / 1e9, int(R[i]["muc_toi_thieu_vnd"]) / 1e9
    P[k] = dict(ten=R[i]["ten_goi"], nganh=n, gia=g, hd=m, dt=1.5 * g / 1.08, tc=.3 * g if k in XL else 0)
M = dict(hd={"dan_dung": 5.0}, dt=18.0, tnl=6.5)
DON = {
    "bổ sung chứng từ hợp đồng trường học 10 tỷ": dict(hd={"dan_dung": 10.0}),
    "liên danh đối tác X (đường dây 11 tỷ, doanh thu 12 tỷ)": dict(hd={"dien": 11.0}, dt=12),
    "liên danh đối tác Y (camera 1,5 tỷ, doanh thu 2 tỷ)": dict(hd={"camera": 1.5}, dt=2),
    "liên danh đối tác Z (cơ điện 24 tỷ, doanh thu 9 tỷ)": dict(hd={"co_dien": 24.0}, dt=9),
}
THANG = 8


def xet(chon=(), trung=(), tin_dung=()):
    hd, dt = dict(M["hd"]), M["dt"]
    for d in chon:
        dt += DON[d].get("dt", 0)
        for n, v in DON[d].get("hd", {}).items():
            hd[n] = max(hd.get(n, 0), v)
    con = M["tnl"] - sum(P[t]["gia"] / THANG for t in trung)
    kq = {}
    for k, p in P.items():
        thieu = []
        if hd.get(p["nganh"], 0) < p["hd"]: thieu.append("hợp đồng tương tự")
        if dt < p["dt"]: thieu.append("doanh thu")
        if con < p["tc"] and k not in tin_dung: thieu.append("nguồn lực tài chính")
        kq[k] = "đã trúng" if k in trung else ("ĐẠT" if not thieu else "thiếu " + ", ".join(thieu))
    return kq, con


if __name__ == "__main__":
    for k, p in P.items():
        print(k, f"giá {p['gia']:.2f} | hợp đồng tương tự {p['hd']:.2f} (thật) | doanh thu {p['dt']:.1f} | tài chính {p['tc']:.2f} (suy ra) |", p["ten"][:70])
    print("\nHiện tại", xet())
    for n in (1, 2, 3):
        b = sorted(((sum(v == "ĐẠT" for v in xet(c)[0].values()), c) for c in itertools.combinations(DON, n)), reverse=True)
        print(f"\nTốt nhất với {n} thay đổi: {b[0][0]}/6 gói", b[0][1], "| kế tiếp", b[1][0] if len(b) > 1 else "")
    c = tuple(list(DON)[:2])
    print("\nChọn 2 thay đổi", xet(c))
    print("Trúng A", xet(c, ("A",)))
    print("Trúng A, có cam kết tín dụng cho B", xet(c, ("A",), ("B",)))
    print("Trúng D", xet(c, ("D",)))
