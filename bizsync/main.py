"""API và giao diện. Chạy: python -m bizsync"""
from __future__ import annotations

import re
import threading
from datetime import date
from functools import lru_cache
from itertools import product
from pathlib import Path
from typing import Literal

from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.responses import FileResponse, Response
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from . import assistant, llm, plan, store
from .engine import Engine
from .extract import extract, read_pdf
from .lab import LIQUID, Lab
from .models import Lever, Party, Person, Scenario, Tender

WEB = Path(__file__).parent / "web"
MAX_FILE = 20_000_000

app = FastAPI(title="BizSync")
_lock = threading.RLock()


class _State:
    def __init__(self):
        self.use(store.load())

    def use(self, ws):
        self.ws = store.with_levers(ws)
        self.engine = Engine(self.ws)
        self.lab = Lab(self.engine)

    def commit(self):
        store.save(self.ws)
        self.use(self.ws)


S = _State()


@app.middleware("http")
async def headers(request, call_next):
    r = await call_next(request)
    r.headers["Content-Security-Policy"] = "default-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self' data:"
    r.headers["X-Content-Type-Options"] = "nosniff"
    if request.url.path.startswith(("/api", "/static")) or request.url.path == "/":
        r.headers["Cache-Control"] = "no-cache"
    return r


@app.get("/api/workspace")
def workspace():
    return dict(**S.ws.model_dump(), llm=llm.configured(), mode=store.active(), has_own=store.has_own())


@app.post("/api/board")
def board(sc: Scenario):
    e = S.engine
    partners = [l for l in sc.levers if l in e.levers and e.levers[l].type == "partner"]
    return dict(**e.board(sc), cross=e.cross(sc), curves={l: e.share_curve(sc, l) for l in partners})


def _known(code: str) -> str:
    if code not in S.engine.tenders:
        raise HTTPException(404, "Không có gói này")
    return code


@app.post("/api/lab/{code}")
def lab(code: str, sc: Scenario):
    return S.lab.view(_known(code), sc)


class PathsIn(BaseModel):
    max_changes: int = 3
    min_share: int = 50
    max_days: int | None = None


@app.post("/api/paths/{code}")
def paths(code: str, q: PathsIn):
    if not (1 <= q.max_changes <= 4 and 20 <= q.min_share <= 80):
        raise HTTPException(422, "Giới hạn tìm kiếm không hợp lệ")
    return S.lab.paths(_known(code), q.max_changes, q.min_share, q.max_days)


class LeverIn(BaseModel):
    type: Literal["hire", "liquid", "settle"]
    role: Literal["manager", "tech", "safety"] = "manager"
    years: int = Field(5, ge=0, le=50)
    contracts: int = Field(2, ge=0, le=100)
    amount: int | None = Field(None, gt=0)
    ongoing: str | None = None
    days: int = Field(10, ge=0, le=365)
    cost: int | None = Field(None, ge=0)


@app.post("/api/levers")
def add_lever(q: LeverIn):
    """Quyết định người dùng tự đặt ra để thử."""
    with _lock:
        n = 1 + max([int(x.id.split("-")[1]) for x in S.ws.custom], default=0)
        base = dict(id=f"them-{n}", type=q.type, days=q.days, cost=q.cost)
        if q.type == "hire":
            what = store.HIRE[q.role]
            lv = Lever(**base, title=f"Thuê thêm {what} ({q.years} năm)", detail="Người dùng tự đặt",
                       person=Person(id=f"them-{n}", name=f"Người thuê thêm, {what}", role=q.role, kinds=store.ALL_KINDS, years=q.years, contracts=q.contracts))
        elif q.type == "liquid":
            if not q.amount:
                raise HTTPException(422, "Cần số tiền tăng thêm")
            lv = Lever(**base, title=f"Thêm {q.amount / 1e9:.2f} tỷ nguồn lực tài chính".replace(".", ","), detail="Góp vốn hoặc hạn mức tín dụng mới", amount=q.amount)
        else:
            o = next((o for o in S.ws.company.ongoing if o.id == q.ongoing), None)
            if not o:
                raise HTTPException(422, "Chọn hợp đồng đang làm")
            lv = Lever(**base, title=f"Quyết toán sớm {o.name}", detail="Hết phần chưa thanh toán nên không còn chiếm nguồn lực hàng tháng", ongoing=o.id)
        S.ws.custom.append(lv)
        S.commit()
    return dict(id=lv.id)


class Tweak(BaseModel):
    days: int = Field(ge=0, le=365)
    cost: int | None = Field(None, ge=0)
    monthly: int | None = Field(None, ge=0)


@app.put("/api/levers/{id}")
def tweak(id: str, q: Tweak):
    if id not in S.engine.levers:
        raise HTTPException(404, "Không có quyết định này")
    with _lock:
        S.ws.tweaks[id] = q.model_dump()
        S.commit()
    return dict(ok=True)


@app.delete("/api/levers/{id}")
def drop_lever(id: str):
    with _lock:
        n = len(S.ws.custom)
        S.ws.custom = [x for x in S.ws.custom if x.id != id]
        if len(S.ws.custom) == n:
            raise HTTPException(404, "Chỉ xoá được quyết định bạn tự thêm")
        S.ws.levers = [x for x in S.ws.levers if x.id != id]
        S.ws.tweaks.pop(id, None)
        S.commit()
    return dict(ok=True)


class SearchIn(BaseModel):
    max_changes: int = 3
    max_days: int = 30
    min_share: int = 50
    target: int | None = None
    must: list[str] = []


@app.post("/api/search")
def search(q: SearchIn):
    if not (1 <= q.max_changes <= 5 and 20 <= q.min_share <= 80):
        raise HTTPException(422, "Giới hạn tìm kiếm không hợp lệ")
    return S.engine.search(q.max_changes, q.max_days, q.target, q.must, q.min_share)


@app.get("/api/unlocks/{code}")
def unlocks(code: str):
    if code not in S.engine.tenders:
        raise HTTPException(404, "Không có gói này")
    return S.engine.unlocks(code)


@app.post("/api/rescue/{code}")
def rescue(code: str, sc: Scenario):
    if code not in S.engine.tenders:
        raise HTTPException(404, "Không có gói này")
    return S.engine.rescue(code, sc)


class AskIn(BaseModel):
    text: str
    scenario: Scenario


@app.post("/api/ask")
def ask(q: AskIn):
    if not q.text.strip() or len(q.text) > 500:
        raise HTTPException(422, "Câu hỏi trống hoặc quá dài")
    return assistant.ask(S.engine, q.text, q.scenario)


def _focus(code: str | None):
    return S.lab if code is None or _known(code) else None


@app.post("/api/plan")
def plan_json(sc: Scenario, code: str | None = None, left: int | None = None):
    return plan.plan(S.engine, sc, _focus(code), code, left)


@app.post("/api/plan.docx")
def plan_docx(sc: Scenario, code: str | None = None, left: int | None = None):
    return Response(plan.docx(S.engine, sc, _focus(code), code, left), media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                    headers={"Content-Disposition": 'attachment; filename="ke-hoach-du-thau.docx"'})


@app.post("/api/extract")
async def read(text: str = Form(""), url: str = Form(""), file: UploadFile | None = File(None)):
    pages = None
    if file and file.filename:
        data = await file.read(MAX_FILE + 1)
        if len(data) > MAX_FILE:
            raise HTTPException(413, "File lớn hơn 20 MB")
        if data[:4] == b"%PDF":
            try:
                text, pages = read_pdf(data)
            except Exception:
                raise HTTPException(422, "Không mở được PDF này")
            if len(text) < 200:
                raise HTTPException(422, "PDF không có lớp chữ. Bản thử chưa nối OCR, hãy dán văn bản")
        else:
            try:
                text = data.decode("utf-8-sig")
            except UnicodeDecodeError:
                raise HTTPException(422, "Chỉ nhận PDF có lớp chữ hoặc file .txt")
    if len(text.strip()) < 80:
        raise HTTPException(422, "Văn bản quá ngắn để đọc điều kiện")
    if url and not re.match(r"https?://", url):
        raise HTTPException(422, "Đường dẫn nguồn phải bắt đầu bằng http")
    t = extract(text, pages, url)
    note = ""
    if llm.configured():
        try:
            t = llm.refine(t, text)
        except Exception:
            note = "LLM không trả lời, đang dùng bộ đọc mẫu câu"
    return dict(tender=t, text=text, note=note)


class Approve(BaseModel):
    tender: Tender
    text: str = ""


@app.post("/api/tenders")
def approve(q: Approve):
    t = q.tender
    if not re.fullmatch(r"[A-Za-z0-9-]{3,40}", t.code):
        raise HTTPException(422, "Cần mã gói gồm chữ, số và gạch nối")
    if t.url and not re.match(r"https?://", t.url):
        raise HTTPException(422, "Đường dẫn nguồn không hợp lệ")
    with _lock:
        t.approved = True
        old = next((i for i, x in enumerate(S.ws.tenders) if x.code == t.code), None)
        if old is None:
            S.ws.tenders.append(t)
        else:
            S.ws.tenders[old] = t
        if q.text:
            store.write_text(t.code, q.text)
        S.commit()
    return dict(code=t.code, replaced=old is not None)


@app.delete("/api/tenders/{code}")
def remove(code: str):
    with _lock:
        n = len(S.ws.tenders)
        S.ws.tenders = [t for t in S.ws.tenders if t.code != code]
        if len(S.ws.tenders) == n:
            raise HTTPException(404, "Không có gói này")
        S.commit()
    return dict(ok=True)


@app.get("/api/tenders/{code}/text")
def tender_text(code: str):
    t = next((t for t in S.ws.tenders if t.code == code), None)
    if not t:
        raise HTTPException(404, "Không có gói này")
    return dict(text=store.text_of(t))


@app.put("/api/company")
def company(c: Party):
    return profile(Profile(company=c, partners=S.ws.partners))


class Profile(BaseModel):
    company: Party
    partners: list[Party] = []


@app.put("/api/profile")
def profile(q: Profile):
    ids = [q.company.id] + [p.id for p in q.partners]
    if len(set(ids)) != len(ids):
        raise HTTPException(422, "Mã đối tác bị trùng")
    for p in [q.company, *q.partners]:
        if not p.name.strip():
            raise HTTPException(422, "Mỗi công ty và đối tác cần có tên")
        if any(o.months_left <= 0 for o in p.ongoing):
            raise HTTPException(422, f"{p.name}: số tháng còn lại của hợp đồng đang làm phải lớn hơn 0")
        if any(x < 0 for x in [p.liquid or 0, *(v or 0 for v in p.revenue.values()), *(k.value for k in p.contracts), *(o.unpaid for o in p.ongoing)]):
            raise HTTPException(422, f"{p.name}: số tiền không được âm")
    with _lock:
        q.company.id, q.company.synthetic = S.ws.company.id, S.ws.company.synthetic
        S.ws.company, S.ws.partners = q.company, q.partners
        S.commit()
    return dict(ok=True)


class Own(BaseModel):
    name: str
    with_tenders: bool = True


@app.post("/api/own")
def create_own(q: Own):
    if not q.name.strip():
        raise HTTPException(422, "Cần tên công ty")
    with _lock:
        S.use(store.create_own(q.name.strip()[:80], q.with_tenders, date.today().year))
    return dict(ok=True)


@app.delete("/api/own")
def drop_own():
    with _lock:
        store.drop_own()
        S.use(store.load())
    return dict(ok=True)


class Mode(BaseModel):
    mode: str


@app.post("/api/mode")
def switch(q: Mode):
    if q.mode not in store.FILES or (q.mode == "rieng" and not store.has_own()):
        raise HTTPException(422, "Chưa có hồ sơ này")
    with _lock:
        store.activate(q.mode)
        S.use(store.load())
    return dict(ok=True)


HERO = dict(code="IB2600617043-00", share=60, levers=["jv-x", "doc-h2", "credit"], shock="liquid")


@lru_cache(maxsize=1)
def _story() -> dict:
    """Ví dụ ở trang giới thiệu: một gói thật và công ty mẫu, mọi trạng thái tính sẵn bằng đúng engine của ứng dụng.
    Khoá là chuỗi bit: liên danh, biên bản, cam kết tín dụng, nguồn lực bị tính thấp."""
    e, code, states = Engine(store.demo()), HERO["code"], {}
    lab = Lab(e)
    for bits in product("01", repeat=4):
        lv = frozenset(l for l, b in zip(HERO["levers"][:2], bits) if b == "1")
        run = lab._variant(("liquid", LIQUID)) if bits[3] == "1" else e
        r = run.tender(code, lv, {"jv-x": HERO["share"]}, (code,) if bits[2] == "1" else (), ())
        states["".join(bits)] = dict(status=r["status"], cells={k: {x: c.get(x) for x in ("status", "have", "need", "unit", "credit")} for k, c in r["cells"].items()})
    t = e.tenders[code]
    p = lab.paths(code)
    return dict(code=code, short=t.short, name=t.name, price=t.price, months=t.months, url=t.url, quote=t.req("finance").source.model_dump(), need=t.req("finance").value,
                states=states, options=p["options"], tried=p["tried"], titles={l: e.levers[l].title for l in e.levers})


@app.get("/api/story")
def story():
    return _story()


@app.get("/api/samples")
def samples():
    """Các bản trích chưa có trong danh mục, để thử khâu đọc mà không cần tự tìm hồ sơ."""
    out = []
    for f in sorted((store.DATA / "doc-thu").glob("*.txt")):
        t = extract(f.read_text(encoding="utf8"))
        out.append(dict(code=f.stem, short=t.short, name=t.name, price=t.price, field=t.field))
    return out


@app.get("/api/samples/{code}")
def sample(code: str):
    f = next((f for f in (store.DATA / "doc-thu").glob("*.txt") if f.stem == code), None)
    if not f:
        raise HTTPException(404, "Không có bản trích này")
    return dict(text=f.read_text(encoding="utf8"))


class Saved(BaseModel):
    name: str
    scenario: Scenario


@app.post("/api/options")
def save_option(q: Saved):
    name = q.name.strip()[:60]
    if not name:
        raise HTTPException(422, "Cần tên phương án")
    with _lock:
        S.ws.options = [o for o in S.ws.options if o["name"] != name] + [dict(name=name, scenario=q.scenario.model_dump())]
        S.commit()
    return S.ws.options


@app.delete("/api/options/{name}")
def drop_option(name: str):
    with _lock:
        S.ws.options = [o for o in S.ws.options if o["name"] != name]
        S.commit()
    return S.ws.options


@app.post("/api/reset")
def reset():
    with _lock:
        store.reset()
        S.use(store.load())
    return dict(ok=True)


app.mount("/static", StaticFiles(directory=WEB), name="static")


@app.get("/")
def index():
    return FileResponse(WEB / "index.html")
