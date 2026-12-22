# -*- coding: utf-8 -*-
"""Dùng chung cho test L5: bàn ví dụ quyển 38, ngữ cảnh, lượt duyệt 1.080 bàn (tính một lần, dùng cho T3, T8)."""
from functools import lru_cache

from conftest import QUY_TAC, doc_csv

from cong_cu import quet_1080 as Q
# TAT_CA_BAN, CO_VIEC, huong_cua: định nghĩa chung ở cong_cu/quet_1080.py (Đợt 2, 13/11/2026)
from cong_cu.quet_1080 import CO_VIEC, TAT_CA_BAN, huong_cua  # noqa: F401
from kmdg.bien_the import ThamSo
from kmdg.l2_phi_ban import lap_ban
from kmdg.l3_trang_thai import trang_thai
from kmdg.l4_cach_cuc import cach_cuc
from kmdg.l5_dung_than import MUC, vai_cua, xet_cau
from kmdg.l5_yeu_to import NguCanh

DA = doc_csv("CQ_L5_dap_an.csv")
VD = {r["stt"]: r for r in doc_csv("CQ_vi_du_38.csv")}
# Chỉ dòng Phi Bàn: bảng L5 có thêm dòng L5D- của Dương Bàn từ 12/11/2026 (nối sau, test riêng ở test_l5_duong_ban.py)
QT5 = {r["ma"]: r for r in doc_csv("quy_tac_L5.csv", QUY_TAC) if r["phai"] == "Phi Bàn"}


def dong(loai, lop=None):
    ds = [r for r in DA if r["loai"] == loai and (lop is None or r["lop"] == lop)]
    assert ds, loai
    return ds


def tru_cua(i):
    """Trụ năm, tháng, ngày và ngày sinh người hỏi cho bàn thứ i (đổi đều để phủ mọi can): bộ trụ 0 của quet_1080."""
    return Q.tru_cua(i, 0)


@lru_cache(maxsize=None)
def ban_vd(stt, v25="a"):
    v = VD[str(stt)]
    return lap_ban(v["don"], int(v["cuc"]), v["gio"], ThamSo(V25=v25))


def nc_vd(stt, nguoi=None, ts=None, su_viec=(), v25="a"):
    v = VD[str(stt)]
    b = ban_vd(stt, v25)
    ts = ts or b.tham_so
    l3 = trang_thai(b, v["ngay"], v["thang"], ts)
    l4 = cach_cuc(b, l3, v["nam"], v["thang"], v["ngay"], ts)
    return NguCanh(b, v["nam"], v["thang"], v["ngay"], nguoi, ts, l3, l4, None, frozenset(su_viec))


@lru_cache(maxsize=None)
def duyet_1080():
    """Lượt duyệt 1.080 bàn × 2 bộ việc × mọi câu: ({mã câu: {kiểu: (chỉ số bàn, việc, câu luận)}}, {loại: số lần}).
    kiểu = (loại, (dung của từng điều kiện)); mỗi kiểu giữ mẫu đầu tiên. Bộ trụ 0, hướng huong_cua(i).
    Tính một lần, lưu theo mã băm kmdg + tệp này (cong_cu/quet_1080.luu; Đợt 2, 13/11/2026)."""
    return Q.luu("duyet_1080", _duyet_1080, (__file__,))


def _duyet_1080():
    mau = {}
    tong = {"ap": 0, "khong_ap": 0, "chua_xet": 0}
    for i, _k, b, tru, l3, l4 in Q.duyet(so_bo_tru=1):
        for sv in (CO_VIEC, frozenset()):
            for m in MUC.values():
                for viec_vai in ((),) + tuple((v,) for v, _, _ in m.vai_theo_viec):
                    s = sv | frozenset(viec_vai)
                    nc = Q.ngu_canh(b, tru, l3, l4, m, s, huong_cua(i))
                    vai = vai_cua(m, s)
                    for c in m.cau:
                        loai, cl, _ = xet_cau(nc, c, vai)
                        tong[loai] += 1
                        kieu = (loai, tuple(d.dung for d in cl.dieu_kien))
                        ds = mau.setdefault(c.ma, {})
                        if kieu not in ds:
                            ds[kieu] = (i, s, cl)
    return mau, tong
