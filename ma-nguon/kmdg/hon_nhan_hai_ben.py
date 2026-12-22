# -*- coding: utf-8 -*-
"""Hôn nhân — năm sinh bên nam / bên nữ và phía người hỏi (bước 4 điểm (3a), 16/12/2026; Thủy Còi quyết theo quyền anh Dũng
giao, bao-cao/buoc-4/PHIEU_DE_XUAT_BUOC_4.md mục «Quyết»). Dùng chung cho hai mục hôn nhân: Dương Bàn DB-HN (TKCM tr.pdf 198
「分别看男、女双方的年命落宫情况」) và Minh Pháp MP-HY (MP-LD tr.pdf 11 「男命为男，女命为女，验其生克及醇疵，总以休门为主决之」).

- `nam_sinh_nam`, `nam_sinh_nu`: can chi năm sinh bên nam / bên nữ, tùy chọn; chỉ hai mục hôn nhân nhận (mục khác → ValueError).
- `vai_ta`: ngoài "主" / "客" như mọi mục, hai mục hôn nhân nhận thêm "男家" (người hỏi ở phía nhà trai) / "女家" (phía nhà gái).
  Phía chỉ dùng để trình bày lời («bên bạn» / «bên kia»), không đổi cách xét (chưa có căn cứ sách).
Không nhập gì thì đầu ra như trước.
"""
import re

from .co_so import LUC_THAP

MUC_HON_NHAN = frozenset(("DB-HN", "MP-HY"))
PHIA = {"男家": "nhà trai", "女家": "nhà gái"}


def kiem_vai_ta(muc: str, vai_ta) -> None:
    """vai_ta: None, "主", "客"; thêm "男家" / "女家" ở mục hôn nhân. Sai (kể cả sai kiểu: danh sách, bảng, số) → ValueError lời Việt."""
    if vai_ta is None:
        return
    if not isinstance(vai_ta, str):   # vòng 2 (Codex VỪA 1): danh sách / bảng làm khóa tra từ điển gây TypeError
        raise ValueError(f"vai_ta phải là chữ ('主', '客'" + (", '男家', '女家'" if muc in MUC_HON_NHAN else "")
                         + f") hoặc None; nhận {type(vai_ta).__name__} {str(vai_ta)[:40]!r}")
    if vai_ta in ("主", "客"):
        return
    if vai_ta in PHIA:
        if muc in MUC_HON_NHAN:
            return
        raise ValueError(f"vai_ta={vai_ta!r} (phía nhà trai / nhà gái) chỉ dùng cho mục hôn nhân "
                         f"({', '.join(sorted(MUC_HON_NHAN))}); mục {muc!r} nhận '主', '客' hoặc bỏ trống")
    raise ValueError(f"vai_ta phải là '主', '客'" + (", '男家', '女家'" if muc in MUC_HON_NHAN else "")
                     + f" hoặc None; nhận {vai_ta!r}")


def kiem_nam_sinh(muc: str, nam_sinh_nam, nam_sinh_nu) -> None:
    """Năm sinh hai bên: None hoặc can chi (vd 庚戌); chỉ mục hôn nhân nhận. Sai → ValueError lời Việt."""
    for ten, x in (("nam_sinh_nam", nam_sinh_nam), ("nam_sinh_nu", nam_sinh_nu)):
        if x is None:
            continue
        if not isinstance(x, str) or x not in LUC_THAP:
            raise ValueError(f"{ten} phải là can chi năm sinh (vd 庚戌); nhận {str(x)[:40]!r}")
        if muc not in MUC_HON_NHAN:
            raise ValueError(f"{ten} chỉ dùng cho mục hôn nhân ({', '.join(sorted(MUC_HON_NHAN))}); mục {muc!r} không nhận")


def phia_loi(vai_ta) -> str | None:
    """"男家" / "女家" → giữ; giá trị khác (主, 客, None, sai kiểu) → None."""
    return vai_ta if isinstance(vai_ta, str) and vai_ta in PHIA else None


# «phía nhà trai» đi cả cụm (vòng 2, Codex NHẸ 2: tránh «phía phía bạn (nhà trai)»)
_TU = re.compile("(?:(?:[Pp]hía|[Bb]ên) )?(?:[Nn]hà trai|[Nn]hà gái)|[Bb]ên nam|[Bb]ên nữ")


def doi_loi(loi: str, vai_ta) -> str:
    """Lời có «nhà trai / nhà gái / bên nam / bên nữ» → «phía bạn (…)» / «bên kia (…)» theo phía người hỏi (chỉ đổi chữ)."""
    phia = phia_loi(vai_ta)
    if not phia:
        return loi
    ta_trai = phia == "男家"

    def thay(mt):
        s = mt.group(0)
        loi = s.lower()
        for dau_cu in ("phía ", "bên "):
            if loi.startswith(dau_cu) and loi[len(dau_cu):] in ("nhà trai", "nhà gái"):
                loi = loi[len(dau_cu):]
        trai = loi in ("nhà trai", "bên nam")
        dau = ("Phía bạn" if trai == ta_trai else "Bên kia") if s[0].isupper() else ("phía bạn" if trai == ta_trai else "bên kia")
        return f"{dau} ({loi})"
    return _TU.sub(thay, loi)
