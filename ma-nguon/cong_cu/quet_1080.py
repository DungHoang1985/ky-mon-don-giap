# -*- coding: utf-8 -*-
"""Quét 1.080 bàn Phi Bàn dùng chung + lưu kết quả quét theo mã băm của kmdg (audit 13/11/2026 V5 a, Đợt 2).

Trước Đợt 2 có 4 lượt quét chép cùng khung (cong_cu/do_cau_chet.py, cong_cu/dem_cap_nguoc.py, tests/l5_chung.duyet_1080,
tests/test_l5_l2b.quet), chiếm 598 / 720 giây của bộ test. Nay:
- `duyet()` là vòng lặp chung: 1.080 bàn (18 cục × 60 giờ) × bộ trụ (năm, tháng, ngày, ngày sinh), tính L3, L4 một lần.
- `tap_ap()` là lượt quét chung của do_cau_chet và dem_cap_nguoc: mỗi mục, mỗi bàn → các tập câu cùng áp trong một tổ
  hợp (bộ trụ × bộ việc × việc đổi vai × hướng 1–9 nếu mục cần hướng). Hai công cụ suy số của mình từ đây.
- `luu(ten, ham, tep_phu)`: lưu kết quả ra .luu-quet/ theo mã băm (SHA-256) của mọi tệp .py trong kmdg, của tệp này, của
  các tệp `tep_phu` (mã của bên dùng) và bản Python. Sửa một dòng kmdg là băm đổi → tính lại; không sửa thì đọc lại
  trong khoảng 1 giây. Đặt biến môi trường KMDG_LUU_QUET=0 để luôn tính lại, không đọc, không ghi.

Kết quả chỉ gồm tuple, frozenset, chuỗi, số và đối tượng dataclass của kmdg (pickle). Thư mục .luu-quet/ do Git bỏ qua.
"""
import hashlib
import os
import pickle
import sys
import tempfile
from functools import lru_cache
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from kmdg.co_so import LUC_THAP  # noqa: E402
from kmdg.l2_phi_ban import lap_ban  # noqa: E402
from kmdg.l3_trang_thai import trang_thai  # noqa: E402
from kmdg.l4_cach_cuc import cach_cuc  # noqa: E402
from kmdg.l5_dung_than import MUC, vai_cua, xet_cau  # noqa: E402
from kmdg.l5_yeu_to import NguCanh, NguoiHoi  # noqa: E402

MA_NGUON = Path(__file__).resolve().parents[1]
THU_MUC_LUU = MA_NGUON / ".luu-quet"
TAT_CA_BAN = [(d, c, g) for d in "阳阴" for c in range(1, 10) for g in LUC_THAP]
TONG_BAN = len(TAT_CA_BAN)
# Việc dạng điều kiện (boi_canh); 立春时刻: L5b quyển 13
CO_VIEC = frozenset({"贼已入境", "儿女病", "新病", "久病", "立春时刻"})
LECH_TRU = ((0, 2, 5, 3), (17, 29, 31, 41), (37, 43, 47, 53))  # 3 bộ trụ; bộ 0 là bộ của tests/l5_chung.py


def tru_cua(i: int, k: int = 0) -> tuple:
    """(năm, tháng, ngày, ngày sinh) của bàn thứ i, bộ trụ k: đổi đều để phủ mọi can."""
    a, b, c, d = LECH_TRU[k]
    return (LUC_THAP[(i * 11 + a) % 60], LUC_THAP[(i * 13 + b) % 60], LUC_THAP[(i * 7 + c) % 60],
            LUC_THAP[(i * 17 + d) % 60])


def huong_cua(i: int) -> int:
    """Cung hướng (QU-11) cho bàn thứ i: đổi đều 1–9 (L5b quyển 6: 访人, 人来访, 访友, 干谒)."""
    return (i * 5 + 1) % 9 + 1


def can_huong(m) -> bool:
    """Mục có vai / điều kiện cần hướng (quét hướng 1–9)."""
    return "huong" in repr((m.vai, m.vai_theo_viec, [c.dk for c in m.cau]))


def bo_viec(m) -> list:
    """[tập việc] của một mục: 2 bộ (có / không việc dạng điều kiện) × (không việc đổi vai, từng việc đổi vai)."""
    return [sv | frozenset(vv) for sv in (CO_VIEC, frozenset())
            for vv in ((),) + tuple((v,) for v, _, _ in m.vai_theo_viec)]


def duyet(so_bo_tru: int = 3, ban=None):
    """Vòng lặp chung: (i, k, bàn, (năm, tháng, ngày, ngày sinh), L3, L4) cho mỗi bàn i, mỗi bộ trụ k."""
    for i in (range(TONG_BAN) if ban is None else ban):
        b = lap_ban(*TAT_CA_BAN[i])
        for k in range(so_bo_tru):
            nam, thang, ngay, sinh = tru = tru_cua(i, k)
            l3 = trang_thai(b, ngay, thang)
            yield i, k, b, tru, l3, cach_cuc(b, l3, nam, thang, ngay)


def nguoi_quet(sinh: str, khoa) -> NguoiHoi:
    """Người trong việc của phép quét: can chi ngày sinh `sinh` (phần tử thứ 4 của bộ trụ) và năm sinh.
    V30 (a) theo chữ sách (11/12/2026): câu 「年命」 / 「本命」 (DT-CY, DT-CH-06…) cần năm sinh; quét không nhập thì các câu đó
    không bao giờ được xét (34 test chậm trượt cuối phiên 31) — nên phép quét nhập cả hai, như người dùng nhập ở web.
    khoa: bàn Phi Bàn (có .cuc.don, .cuc.cuc) hoặc khóa (độn, cục, giờ) của TAT_CA_BAN. Năm sinh = chỉ số ngày sinh × 7 + 11 + 13 × j
    (mod 60), j = 0–17 là thứ tự (độn, cục): mọi trụ của một bộ trụ là hàm của giờ, nên thêm j để can năm sinh không bị khóa theo can
    giờ (phản biện phiên 32: không có j thì 3 bộ trụ chỉ cho 2 quan hệ can năm sinh – can giờ; có j thì đủ 10 × 10 cặp can)."""
    don, cuc = (khoa.cuc.don, khoa.cuc.cuc) if hasattr(khoa, "cuc") else khoa[:2]
    j = (0 if don == "阳" else 9) + cuc - 1
    return NguoiHoi(nam_sinh=LUC_THAP[(LUC_THAP.index(sinh) * 7 + 11 + 13 * j) % 60], ngay_sinh=sinh)


def ngu_canh(b, tru, l3, l4, m, s, h):
    nam, thang, ngay, sinh = tru
    nc = NguCanh(b, nam, thang, ngay, nguoi_quet(sinh, b), None, l3, l4, None, s, h)
    if m.chu_v29:
        nc.v29 = m.chu_v29
    return nc


def tap_ap(muc=None, so_bo_tru: int = 3, ban=None) -> dict:
    """{mã mục: {chỉ số bàn: frozenset(tuple câu áp đã xếp)}}: mỗi tổ hợp (bộ trụ × bộ việc × hướng) của một bàn cho một
    tập câu áp (xét từng câu, chưa tính ưu tiên L5-QU-15); giữ các tập khác nhau. Không giữ đối tượng kết quả (bài học
    L-2b). muc: danh sách mã mục (mặc định mọi mục); ban: danh sách chỉ số bàn (mặc định 1.080)."""
    ds_muc = [MUC[m] for m in (muc or MUC)]
    viec = {m.ma: [(s, vai_cua(m, s)) for s in bo_viec(m)] for m in ds_muc}
    huong = {m.ma: (range(1, 10) if can_huong(m) else (None,)) for m in ds_muc}
    ra = {m.ma: {} for m in ds_muc}
    for i, _k, b, tru, l3, l4 in duyet(so_bo_tru, ban):
        for m in ds_muc:
            tap = ra[m.ma].setdefault(i, set())
            for s, vai in viec[m.ma]:
                for h in huong[m.ma]:
                    nc = ngu_canh(b, tru, l3, l4, m, s, h)
                    tap.add(tuple(c.ma for c in m.cau if xet_cau(nc, c, vai)[0] == "ap"))
    return {mm: {i: frozenset(t) for i, t in d.items()} for mm, d in ra.items()}


@lru_cache(maxsize=None)
def tap_ap_day_du() -> dict:
    """tap_ap() đủ (mọi mục, 3 bộ trụ, 1.080 bàn), lưu theo mã băm; nhớ thêm trong tiến trình: do_cau_chet và
    dem_cap_nguoc cùng dùng, nên kể cả khi KMDG_LUU_QUET=0 cũng chỉ tính một lần (trước đó tính 2 lần, đo 13/11:
    246 + 202 giây). Bên dùng chỉ đọc, không sửa kết quả."""
    return luu("tap_ap", tap_ap)


# ---------- lưu kết quả quét ----------
def _bam(ten: str, tep_phu) -> str:
    h = hashlib.sha256()
    h.update(f"{ten}|{sys.version_info[0]}.{sys.version_info[1]}|{pickle.HIGHEST_PROTOCOL}".encode())
    tep = sorted((MA_NGUON / "kmdg").rglob("*.py")) + [Path(__file__).resolve()] + [Path(p).resolve() for p in tep_phu]
    for p in tep:
        h.update(p.relative_to(MA_NGUON).as_posix().encode() if p.is_relative_to(MA_NGUON) else p.name.encode())
        h.update(b"\0" + p.read_bytes() + b"\0")
    return h.hexdigest()[:24]


def tep_luu(ten: str, tep_phu=()) -> Path:
    py = f"py{sys.version_info[0]}{sys.version_info[1]}"
    return THU_MUC_LUU / f"{ten}-{py}-{_bam(ten, tep_phu)}.pickle"


def luu(ten: str, ham, tep_phu=()):
    """Kết quả ham() — đọc từ .luu-quet/ nếu đã có bản cùng mã băm, không thì tính rồi ghi (ghi tệp tạm rồi đổi tên).
    Bản cũ cùng tên, cùng bản Python bị xóa khi ghi bản mới. Nhiều tiến trình cùng ghi: trên Windows đổi tên có thể bị
    từ chối khi tiến trình khác đang mở tệp đích (rà soát Đợt 2) → bỏ tệp tạm, vẫn trả kết quả vừa tính (bản của tiến
    trình kia cùng mã băm nên cùng nội dung)."""
    if os.environ.get("KMDG_LUU_QUET", "1") == "0":
        return ham()
    p = tep_luu(ten, tep_phu)
    if p.exists():
        try:
            with p.open("rb") as f:
                return pickle.load(f)
        except Exception:  # noqa: BLE001 — tệp hỏng / dở: tính lại
            pass
    kq = ham()
    THU_MUC_LUU.mkdir(exist_ok=True)
    fd, tam = tempfile.mkstemp(dir=THU_MUC_LUU, prefix=p.stem, suffix=".tam")
    try:
        with os.fdopen(fd, "wb") as f:
            pickle.dump(kq, f, protocol=pickle.HIGHEST_PROTOCOL)
        os.replace(tam, p)
    except OSError:
        try:
            os.unlink(tam)
        except OSError:
            pass
        return kq
    for cu in THU_MUC_LUU.glob(p.name.rsplit("-", 1)[0] + "-*.pickle"):
        if cu != p:
            try:
                cu.unlink()
            except OSError:
                pass
    return kq
