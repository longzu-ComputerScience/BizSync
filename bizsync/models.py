"""Lược đồ dùng chung cho trích xuất, kiểm chứng, engine và API. Tiền tính bằng đồng."""
from __future__ import annotations

from typing import Literal, Optional

from pydantic import BaseModel, Field

Status = Literal["pass", "unknown", "fail"]
Kind = Literal["road", "civil", "infra", "it", "other"]


class Source(BaseModel):
    line: Optional[int] = None  # dòng trong văn bản đã đọc
    page: Optional[int] = None  # trang, chỉ có khi đọc từ PDF
    quote: str = ""


class Position(BaseModel):
    title: str
    role: Literal["manager", "tech", "safety", "other"]
    count: int = 1
    min_years: Optional[int] = None
    min_contracts: Optional[int] = None
    source: Source = Source()


class Requirement(BaseModel):
    """Một tiêu chí. `value` là ngưỡng chính, các trường còn lại chỉ dùng cho loại cần tới."""

    type: Literal["revenue", "finance", "similar", "staff", "net_worth", "history", "tax", "warranty"]
    value: Optional[int] = None
    years: Optional[int] = None  # số năm lấy bình quân doanh thu
    credit_allowed: bool = False
    credit_value: Optional[int] = None
    kind: Optional[Kind] = None
    grade: Optional[int] = None
    count: int = 1
    total: Optional[int] = None  # X trong trường hợp yêu cầu nhiều công trình
    since: Optional[str] = None  # ISO, mốc bắt đầu tính hợp đồng tương tự
    positions: list[Position] = []
    source: Source = Source()
    checks: list[dict] = []  # kết quả của verify.py


class Tender(BaseModel):
    code: str
    name: str
    short: str
    owner: str = ""
    place: str = ""
    field: Literal["works", "goods", "service", "other"] = "other"
    price: Optional[int] = None
    months: Optional[float] = None
    closing: Optional[str] = None
    url: str = ""
    read_on: str = ""
    requirements: list[Requirement] = []
    manual: list[str] = []  # phần không chấm tự động, để người xét
    unread: list[str] = []  # tiêu chí văn bản có nhắc nhưng bộ đọc không lấy được
    approved: bool = False
    reader: str = "rules"  # bộ đọc đã tạo ra bản này

    def req(self, type_: str) -> Optional[Requirement]:
        return next((r for r in self.requirements if r.type == type_), None)


class Contract(BaseModel):
    id: str
    name: str
    kind: Kind
    grade: Optional[int] = None
    value: int
    completed: Optional[str] = None
    missing: list[str] = []  # chứng từ còn thiếu; rỗng nghĩa là đủ


class Ongoing(BaseModel):
    id: str
    name: str
    unpaid: int
    months_left: float


class Person(BaseModel):
    id: str
    name: str
    role: Literal["manager", "tech", "safety"]
    kinds: list[Kind]
    years: int
    contracts: int


class Party(BaseModel):
    id: str
    name: str
    synthetic: bool = True
    revenue: dict[str, Optional[int]] = {}
    liquid: Optional[int] = None  # TNL
    net_worth: Optional[int] = None
    defaults: Optional[int] = None  # số hợp đồng không hoàn thành do lỗi nhà thầu
    tax_done: Optional[bool] = None
    warranty: Optional[bool] = None
    contracts: list[Contract] = []
    ongoing: list[Ongoing] = []
    staff: list[Person] = []


class Lever(BaseModel):
    """Một thay đổi có thể thử. Luôn là 'dự kiến' cho tới khi có chứng từ."""

    id: str
    type: Literal["document", "partner", "hire", "settle", "liquid"]
    title: str
    detail: str
    days: int
    contract: Optional[str] = None
    partner: Optional[str] = None
    share: int = 60  # phần của công ty khi liên danh, %
    fields: list[str] = []
    person: Optional[Person] = None
    ongoing: Optional[str] = None
    amount: Optional[int] = None
    cost: Optional[int] = None  # chi phí một lần, do người dùng ước tính
    monthly: Optional[int] = None  # chi phí mỗi tháng trong thời gian thực hiện gói


class Scenario(BaseModel):
    levers: list[str] = []
    shares: dict[str, int] = {}  # lever id -> phần của công ty, %
    credits: list[str] = []  # mã gói có cam kết tín dụng
    wins: list[str] = []  # mã gói giả định trúng, theo thứ tự


class Workspace(BaseModel):
    company: Party
    partners: list[Party]
    levers: list[Lever]
    credit_days: int = 7
    credit_fee: Optional[float] = None  # phí cam kết tín dụng, % giá trị cam kết
    custom: list[Lever] = []  # quyết định người dùng tự thêm
    tweaks: dict[str, dict] = {}  # số ngày, chi phí người dùng sửa cho từng quyết định
    tenders: list[Tender] = []
    options: list[dict] = Field(default_factory=list)  # phương án người dùng lưu
