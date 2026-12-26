import importlib
import io
import tempfile
from pathlib import Path

import pytest
from docx import Document
from fastapi.testclient import TestClient

DATA = Path(__file__).parent.parent / "data"
BT, VH = "IB2600249677-00", "IB2600617043-00"


@pytest.fixture
def api(monkeypatch):
    for k in ("BIZSYNC_LLM_URL", "BIZSYNC_LLM_MODEL", "BIZSYNC_LLM_KEY"):
        monkeypatch.delenv(k, raising=False)
    with tempfile.TemporaryDirectory(prefix="bizsync-") as d:
        monkeypatch.setenv("BIZSYNC_VAR", d)
        from bizsync import main, store
        importlib.reload(store); importlib.reload(main)
        yield TestClient(main.app)


def text(code):
    return (DATA / "doc-thu" / f"{code}.txt").read_text(encoding="utf8")


def test_them_goi_roi_tinh_lai_va_con_sau_khi_mo_lai(api):
    d = api.post("/api/extract", data={"text": text("IB2500089388-00")}).json()
    assert d["tender"]["approved"] is False
    assert len(api.get("/api/workspace").json()["tenders"]) == 10  # chưa duyệt thì chưa vào mô phỏng
    api.post("/api/tenders", json=d)
    assert api.post("/api/board", json={}).json()["total"] == 11
    from bizsync import store
    assert len(store.load().tenders) == 11
    api.post("/api/reset")
    assert api.post("/api/board", json={}).json()["total"] == 10


@pytest.mark.parametrize("data, code", [({"text": "ngắn"}, 422), ({"text": "x" * 200, "url": "javascript:alert(1)"}, 422)])
def test_dau_vao_sai(api, data, code):
    assert api.post("/api/extract", data=data).status_code == code


def test_pdf_hong_va_ma_goi_doc_hai(api):
    assert api.post("/api/extract", files={"file": ("a.pdf", b"%PDF-hong")}).status_code == 422
    d = api.post("/api/extract", data={"text": text("IB2500089388-00")}).json()
    d["tender"]["code"] = "../../x"
    assert api.post("/api/tenders", json=d).status_code == 422


@pytest.mark.parametrize("name, code, similar", [("ba-tri-cot", BT, 7_296_000_000), ("vu-ban-bang", "IB2600594199-00", 9_838_680_000)])
def test_pdf_that_doc_nhu_ban_chu(api, name, code, similar):
    """Câu trong PDF bị ngắt theo bề rộng trang hoặc ô bảng, vẫn phải ra đúng như dán văn bản."""
    pdf = (Path(__file__).parent / f"pdf/{name}.pdf").read_bytes()
    a = api.post("/api/extract", files={"file": ("a.pdf", pdf)}).json()["tender"]
    b = api.post("/api/extract", data={"text": (DATA / "goi-thau" / f"{code}.txt").read_text(encoding="utf8")}).json()["tender"]
    pick = lambda t: {r["type"]: (r["value"], r["count"], r["credit_allowed"], r["credit_value"], r["grade"], [(p["role"], p["count"], p["min_years"]) for p in r["positions"]]) for r in t["requirements"]}
    assert pick(a) == pick(b) and not a["unread"]
    r = next(r for r in a["requirements"] if r["type"] == "similar")
    assert r["value"] == similar and r["source"]["page"] >= 2 and all(c["ok"] for c in r["checks"])


def test_pdf_so_nguoi_nam_cuoi_trang_khong_bi_coi_la_so_trang(api):
    pdf = (Path(__file__).parent / "pdf/so-luong-cuoi-trang.pdf").read_bytes()
    t = api.post("/api/extract", files={"file": ("a.pdf", pdf)}).json()["tender"]
    assert [p["count"] for r in t["requirements"] for p in r["positions"]] == [1, 2, 1]


def test_thieu_so_luong_nguoi_thi_canh_bao(api):
    raw = text("IB2500212701-00").replace("- Số lượng\n2\n", "- Số lượng\n", 1)
    t = api.post("/api/extract", data={"text": raw}).json()["tender"]
    staff = next(r for r in t["requirements"] if r["type"] == "staff")
    assert any(not c["ok"] and "số lượng người" in c["text"] for c in staff["checks"])


def test_sua_cong_ty_thi_ket_qua_doi(api):
    c = api.get("/api/workspace").json()["company"]
    c["liquid"] = None
    api.put("/api/company", json=c)
    b = api.post("/api/board", json={}).json()
    assert b["open"] == 1 and b["ledger"]["left"] is None


@pytest.mark.parametrize("cau, dieu_kien", [
    ("nếu trúng Ba Tri thì sao", lambda s: s["wins"] == [BT]),
    ("liên danh X 55%", lambda s: s["levers"] == ["jv-x"] and s["shares"] == {"jv-x": 55}),
    ("bổ sung nghiệm thu H2", lambda s: s["levers"] == ["doc-h2"]),
    ("xin cam kết tín dụng cho Văn Hán và thuê thêm cán bộ an toàn", lambda s: s["credits"] == [VH] and s["levers"] == ["hire-at"]),
    ("bo gia dinh trung Ba Tri", lambda s: s["wins"] == []),
    ("bo sung nghiem thu H2", lambda s: s["levers"] == ["doc-h2"]),
    ("vì sao Yên Trung chưa đạt", lambda s: s["wins"] == []),
])
def test_hoi_bang_cau(api, cau, dieu_kien):
    r = api.post("/api/ask", json={"text": cau, "scenario": {}}).json()
    assert r["understood"] and r["source"] == "rules" and dieu_kien(r["scenario"]), r


def test_cau_khong_hieu_thi_noi_khong_hieu(api):
    r = api.post("/api/ask", json={"text": "hôm nay trời đẹp", "scenario": {}}).json()
    assert not r["understood"]


def test_ke_hoach_bo_gia_dinh_trung_va_xuat_word(api):
    sc = {"levers": ["doc-h2", "jv-x"], "shares": {"jv-x": 60}, "wins": [BT]}
    p = api.post("/api/plan", json=sc).json()
    assert p["open"] == 7 and all(t["serves"] for t in p["todo"])
    assert any(r["win"] == "Ba Tri" and "Văn Hán" in r["lose"] for r in p["risks"])
    d = Document(io.BytesIO(api.post("/api/plan.docx", json=sc).content))
    body = "\n".join(x.text for x in d.paragraphs) + "\n".join(c.text for t in d.tables for r in t.rows for c in r.cells)
    assert "giả lập" in body and "Ba Tri" in body and "không phải kết luận pháp lý" in body


def test_llm_bia_so_thi_bi_loai(api, monkeypatch):
    """Dùng LLM giả để kiểm hàng rào, không phải kết quả của mô hình thật."""
    from bizsync import llm
    s = text("IB2500241604-00")
    real = next(l for l in s.splitlines() if "V1 5.348.875.000" in l)
    monkeypatch.setenv("BIZSYNC_LLM_URL", "http://gia-lap"); monkeypatch.setenv("BIZSYNC_LLM_MODEL", "gia-lap")
    monkeypatch.setattr(llm, "chat", lambda *_: {"requirements": [
        {"type": "similar", "value": 5348875000, "kind": "road", "grade": 4, "quote": real},
        {"type": "revenue", "value": 99000000000, "quote": "doanh thu bình quân tối thiểu 99 tỷ"},
        {"type": "finance", "value": 1, "quote": real}]})
    t = api.post("/api/extract", data={"text": s}).json()["tender"]
    got = {r["type"]: r["value"] for r in t["requirements"]}
    assert t["reader"] == "llm" and got["similar"] == 5348875000
    assert got["revenue"] == 16336646000 and got["finance"] == 3594063000  # số bịa bị loại, giữ số của bộ đọc mẫu câu


def test_llm_loi_thi_quay_ve_mau_cau(api, monkeypatch):
    monkeypatch.setenv("BIZSYNC_LLM_URL", "http://127.0.0.1:9"); monkeypatch.setenv("BIZSYNC_LLM_MODEL", "x")
    d = api.post("/api/extract", data={"text": text("IB2500089388-00")}).json()
    assert d["note"] and d["tender"]["reader"] == "rules"


def test_nang_luc_chung_giam_khi_trung(api):
    now = api.post("/api/board", json={}).json()["resources"]
    two = dict(levers=["doc-h2", "jv-x"], shares={"jv-x": 60}, wins=[BT, "IB2600594199-00"])
    r = api.post("/api/board", json=two).json()["resources"]
    m = r["finance"][0]
    assert now["finance"][0]["left"] == 9e9 - 8.4e9 / 6 - 4.2e9 / 2
    assert abs(m["left"] - (m["liquid"] - m["ongoing"] - m["won"])) < 1 and m["won"] > 0
    assert [x["busy"] for x in r["staff"]] == [2, 2, 2] and r["finance"][1]["id"] == "X"
    assert sum(k["ok"] for k in now["proof"]) == 4 and all(k["ok"] for k in r["proof"])


def test_cach_giu_lai_goi_da_mat(api):
    """Đề xuất giữ gói phải đúng khi bật thật, và không được làm mất gói đã trúng."""
    sc = dict(levers=["doc-h2", "jv-x"], shares={"jv-x": 60}, wins=[BT, "IB2600594199-00"], credits=[])
    got = api.post("/api/rescue/IB2600632268-00", json=sc).json()
    assert [g["set"] for g in got] == [["hire-at"]]
    b = api.post("/api/board", json={**sc, "levers": sc["levers"] + ["hire-at"]}).json()
    assert {r["code"]: r["status"] for r in b["rows"]}["IB2600632268-00"] == "pass" and not b["refused"]


def test_ho_so_rieng_tach_khoi_du_lieu_mau(api):
    assert api.post("/api/own", json={"name": " "}).status_code == 422
    api.post("/api/own", json={"name": "Công ty thử", "with_tenders": True})
    w = api.get("/api/workspace").json()
    assert (w["mode"], w["company"]["name"], len(w["tenders"])) == ("rieng", "Công ty thử", 10)
    b = api.post("/api/board", json={}).json()
    assert b["open"] == 0 and b["unknown"] > 0 and b["ledger"]["left"] is None  # chưa khai thì chưa rõ, không mượn số công ty mẫu
    c = w["company"]
    c.update(revenue={y: 60_000_000_000 for y in c["revenue"]}, liquid=40_000_000_000, net_worth=9_000_000_000, defaults=0, tax_done=True, warranty=True)
    c["contracts"] = [dict(id="A", name="Đường liên huyện", kind="road", grade=3, value=30_000_000_000, completed="2025-02-01", missing=["biên bản"])]
    c["staff"] = [dict(id=f"{r}{i}", name=f"{r}{i}", role=r, kinds=["road", "infra", "civil"], years=10, contracts=5) for r in ("manager", "tech", "safety") for i in range(3)]
    assert api.put("/api/profile", json={"company": c, "partners": []}).status_code == 200
    w, b = api.get("/api/workspace").json(), api.post("/api/board", json={}).json()
    lv = next(x["id"] for x in w["levers"] if x["type"] == "document")
    after = api.post("/api/board", json={"levers": [lv]}).json()
    assert after["open"] > b["open"]  # bổ sung chứng từ cho hợp đồng do người dùng khai thì gói mở ra
    api.post("/api/mode", json={"mode": "mau"})
    assert api.get("/api/workspace").json()["company"]["name"] == "Công ty M" and api.post("/api/board", json={}).json()["open"] == 3
    api.post("/api/reset")
    api.post("/api/mode", json={"mode": "rieng"})
    assert api.get("/api/workspace").json()["company"]["liquid"] == 40_000_000_000  # khôi phục mẫu không đụng hồ sơ riêng
    api.delete("/api/own")
    assert api.get("/api/workspace").json()["mode"] == "mau" and api.post("/api/mode", json={"mode": "rieng"}).status_code == 422


def test_doi_tac_moi_thanh_quyet_dinh(api):
    w = api.get("/api/workspace").json()
    z = {**w["partners"][0], "id": "Z", "name": "Đối tác Z"}
    api.put("/api/profile", json={"company": w["company"], "partners": w["partners"] + [z]})
    w2 = api.get("/api/workspace").json()
    assert [x["id"] for x in w2["levers"]] == [x["id"] for x in w["levers"]] + ["tu-jv-Z"]
    assert api.post("/api/board", json={"levers": ["tu-jv-Z"]}).json()["open"] >= api.post("/api/board", json={"levers": ["jv-x"]}).json()["open"]
    bad = {**w["company"], "ongoing": [dict(id="D", name="D", unpaid=1, months_left=0)]}
    assert api.put("/api/profile", json={"company": bad, "partners": []}).status_code == 422



def test_ban_trich_co_san(api):
    s = api.get("/api/samples").json()
    assert len(s) == 8 and len(api.get("/api/samples/" + s[0]["code"]).json()["text"]) > 1000
    assert api.get("/api/samples/..%2F..%2Fcong-ty").status_code == 404


def test_phong_thu_so_cach_va_ke_hoach_cho_mot_goi(api):
    sc = {"levers": ["jv-x", "doc-h2"], "shares": {"jv-x": 60}}
    v = api.post(f"/api/lab/{VH}", json=sc).json()
    assert v["row"]["status"] == "pass" and len(v["shocks"]) == 7
    assert api.post(f"/api/paths/{VH}", json={}).json()["options"]
    assert api.post("/api/lab/khong-co", json={}).status_code == 404
    p = api.post(f"/api/plan?code={VH}&left=8", json=sc).json()["focus"]
    assert [t["late"] for t in p["todo"] if t["id"] == "jv-x"] == [True] and p["risks"]
    body = Document(io.BytesIO(api.post(f"/api/plan.docx?code={VH}&left=8", json=sc).content))
    text_ = "\n".join(x.text for x in body.paragraphs) + "\n".join(c.text for t in body.tables for r in t.rows for c in r.cells)
    assert "Văn Hán" in text_ and "trễ hạn" in text_ and "Dự phòng" in text_ and "giả lập" in text_


def test_tu_them_quyet_dinh_doi_ket_qua_va_xoa_duoc(api):
    before = api.post(f"/api/lab/{VH}", json={}).json()["row"]["cells"]["finance"]["have"]
    i = api.post("/api/levers", json={"type": "liquid", "amount": 5_000_000_000, "cost": 1_000_000, "days": 12}).json()["id"]
    v = api.post(f"/api/lab/{VH}", json={"levers": [i]}).json()
    assert v["row"]["cells"]["finance"]["have"] == before + 5e9 and v["cost"] == 1_000_000 and v["days"] == 12
    api.put(f"/api/levers/{i}", json={"days": 3, "cost": 2_000_000})
    assert api.post(f"/api/lab/{VH}", json={"levers": [i]}).json()["days"] == 3
    assert api.post("/api/levers", json={"type": "liquid"}).status_code == 422
    assert api.delete("/api/levers/jv-x").status_code == 404
    api.delete(f"/api/levers/{i}")
    assert i not in {l["id"] for l in api.get("/api/workspace").json()["levers"]}


def test_vi_du_trang_gioi_thieu_tinh_bang_engine(api):
    s = api.get("/api/story").json()["states"]
    assert [s[k]["status"] for k in ("0000", "1000", "1100", "1101", "1111")] == ["fail", "unknown", "pass", "fail", "pass"]
