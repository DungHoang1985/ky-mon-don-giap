# -*- coding: utf-8 -*-
"""Khối `loi_luan.tra_loi` (kmdg/tra_loi.py, kmdg/vi_dieu_kien.py; thiết kế 23/12/2026 mục 5, anh Dũng duyệt khuôn 23/12/2026).

Máy không được thêm ý: mỗi vế có mã và trang đúng của mã, sinh lại phải ra đúng chữ, có kết luận thì có «Vì sao», cặp trái nhau có lời gộp,
hướng khớp bảng hướng, từ chuyên môn có giải nghĩa ở lần đầu, chỉ xin nhập khi có giá trị đổi được kết luận. Mỗi phép kiểm có ca cố ý sai.
"""
import copy
import re
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

from kmdg import loi_luan as LL
from kmdg import tra_loi as TL
from kmdg import vi_dieu_kien as VDK
from kmdg import xuat_json as X
from kmdg.l5_dung_than import MUC as MUC_PB
from kmdg.l5_duong_ban_dung_than import CAT_TINH, HUNG_TINH
from kmdg.l5_duong_ban_dung_than import MUC as MUC_DB
from kmdg.l5_minh_phap_dung_than import MUC as MUC_MP
from kmdg.nguon_quy_tac import NGUON_QUY_TAC
from kmdg.nhan_cau_bang import NHAN_CAU

CA1 = ("DB-GZ", "2027-04-18T19:15:00+07:00")
CA2 = ("DT-GY", "2027-01-22T19:15:00+07:00")
CA4 = ("DB-DK", "2027-02-21T09:15:00+07:00")
GIO = ("2026-12-08T17:45:00+07:00", "2027-03-21T09:05:00+07:00", "2027-07-02T23:35:00+07:00", "2027-02-21T09:15:00+07:00")


def _luan(muc, t, **k):
    f = (X.lap_luan_doan_json if muc in MUC_PB else X.lap_luan_doan_muc_chuyen_ban_json if muc in MUC_DB
         else X.lap_luan_doan_muc_minh_phap_json)
    return f(t, muc, **k)["luan_doan"]


def _tl(muc, t, **k):
    return _luan(muc, t, **k)["loi_luan"]["tra_loi"]


def _phan(tl, phan):
    return [e["loi"] for e in tl if e["phan"] == phan]


@pytest.fixture(scope="module")
def ca():
    return {c[0]: _luan(*c) for c in (CA1, CA2, CA4)}


def _kiem(ld, muc, tl=None, goc=None, nn=None):
    ll = dict(ld["loi_luan"], **({"tra_loi": tl} if tl is not None else {}), **({"nhin_ngay": nn} if nn is not None else {}))
    return TL.kiem_tra_loi(ll, ld["goi_y_huong"], muc, goc)


# ---------------------------------------------------------------- bốn ca mẫu anh duyệt (ca 3 là Chọn ngày, ở kho web)

def test_ca_1_xin_viec(ca):
    tl = ca["DB-GZ"]["loi_luan"]["tra_loi"]
    assert _phan(tl, "tra_loi") == ["Có khả năng được việc, nếu bạn cố gắng."]
    assert _phan(tl, "muc_chac") == ["Sách nói khá rõ, nghiêng một chiều nhưng còn điểm trái hoặc cảnh báo."]
    vs, = _phan(tl, "vi_sao")
    assert vs.startswith("Ô của bạn khắc (") and "cố gắng thì vẫn có được việc làm (Thần Kỳ Chi Môn tr. 213)" in vs
    tc, = _phan(tl, "trai_chieu")
    assert "hai dấu hiệu ngược nhau (lời sách theo bàn, không phải nhận xét về người thật): trung hậu; và tham lam, độc ác" in tc and "Sách không nói bên nào đúng hơn" in tc
    nl = " ".join(_phan(tl, "nen_lam"))
    assert "Chủ động làm trước, đừng ngồi chờ" in nl and "ở hướng Tây (tính từ chỗ bạn xuất phát) thì nên đi; ở Đông và Đông Bắc thì nên tránh" in nl
    assert not _phan(tl, "doi_ket_luan")   # thử đủ 60 năm sinh, kết luận không đổi


def test_ca_2_nho_viec_giu_hai_chieu(ca):
    """Anh Dũng chọn cách đọc 2 của CQ tr. 35 (23/12/2026): DT-GY-03 chỉ là một dấu hiệu → vẫn hai chiều."""
    tl = ca["DT-GY"]["loi_luan"]["tra_loi"]
    assert ca["DT-GY"]["loi_luan"]["nghieng"] == "lan"
    dau, = _phan(tl, "tra_loi")
    assert dau == ("Đi gặp lúc này không lợi, nên hoãn nếu được. Còn người ta có giúp hay không thì sách chưa kết luận được: có một câu "
                   "thuận, một câu nghịch.")
    assert _phan(tl, "muc_chac") == ["Sách nói chưa rõ, vì lời sách trái nhau."]
    assert len(_phan(tl, "cau_thuan")) == len(_phan(tl, "cau_nghich")) == 1
    assert "chưa nên đi gặp lúc này" in _phan(tl, "trai_chieu")[0]   # câu đầu thắng
    assert any("xấu nhất là nơi đến ở hướng Đông Nam" in s for s in _phan(tl, "nen_lam"))
    assert any("Ra mắt người quyền quý" in s for s in _phan(tl, "nen_lam"))
    assert not _phan(tl, "doi_ket_luan")


def test_ca_4_vay_tien(ca):
    tl = ca["DB-DK"]["loi_luan"]["tra_loi"]
    assert _phan(tl, "tra_loi") == ["Vay lúc này nghiêng về không thành; chưa nên đi hỏi."]
    assert _phan(tl, "muc_chac")[0].startswith("Sách nói khá rõ, ")
    assert "“trống” (sách gọi vậy khi ô chưa đủ sức; không có nghĩa là hết tiền)" in _phan(tl, "vi_sao")[0]
    tc, = _phan(tl, "trai_chieu")
    assert "Đông Bắc là hướng duy nhất không phải tránh" in tc and tc.endswith("chưa nên đi hỏi lúc này.")
    nl, = _phan(tl, "nen_lam")
    assert "sách nói đi hướng này được nhưng không suôn sẻ" in nl and "bảy hướng còn lại đều nên tránh" in nl
    assert _phan(tl, "chi_tiet")[0].startswith("Nhanh hay chậm thì chưa rõ")
    assert not _phan(tl, "doi_ket_luan")


# ---------------------------------------------------------------- phép kiểm trên mọi mục

def _quet(muc_ds, monkeypatch):
    """Mọi mục × GIO: 0 lỗi; nghiêng tính lại ở tra_loi trùng nghiêng của lõi; ô xin nhập có giá trị đổi được kết luận."""
    monkeypatch.setattr(X, "them_viet", lambda x: x)   # Việt hóa JSON không đụng loi_luan, chiếm phần lớn thời gian
    goc_ghep, du = TL.ghep, []
    monkeypatch.setattr(TL, "ghep", lambda d: du.append(d) or goc_ghep(d))
    loi, so = [], []
    for muc in muc_ds:
        for t in GIO:
            ld = _luan(muc, t)
            loi += [f"{muc} {t}: {e}" for e in _kiem(ld, muc)]
            so.append((TL.so_chu(ld["loi_luan"]["nhin_ngay"]), muc, t))
            d = du[-1]
            if TL.chia_nhom(d.v.ap, d.ta)[2] != ld["loi_luan"]["nghieng"]:
                loi.append(f"{muc} {t}: nghiêng tính lại khác lõi")
    # trần 110 chữ là mục tiêu, đủ cảnh báo đi trước (Thủy Còi quyết 23/12/2026): lượt dài không phải lỗi, nhưng phải hiếm và có giới hạn
    dai = [x for x in so if x[0] > TL.TOI_DA_CHU]
    assert len(dai) <= 0.1 * len(so) + 3 and max(so)[0] <= 175, dai
    assert not loi, loi[:10]


def test_quet_nhanh(monkeypatch):
    _quet(["DT-GY", "DT-ZR", "DB-DK", "DB-HT", "MP-QC"], monkeypatch)


@pytest.mark.slow
@pytest.mark.parametrize("muc_ds", [list(MUC_PB)[0::2], list(MUC_PB)[1::2], list(MUC_DB) + list(MUC_MP)], ids=["pb1", "pb2", "db_mp"])
def test_quet_moi_muc(muc_ds, monkeypatch):
    _quet(muc_ds, monkeypatch)


# ---------------------------------------------------------------- ca cố ý sai (mỗi phép kiểm một ca, phải trượt)

def _sua(tl, phan, **moi):
    tl = copy.deepcopy(tl)
    e = next(e for e in tl if e["phan"] == phan)
    for k, v in moi.items():
        e[k] = v(e[k]) if callable(v) else v
    return tl


SAI = {
    "xoa_can_cu": ("DB-DK", lambda tl: _sua(tl, "vi_sao", can_cu=[]), "không có mã căn cứ"),
    "ma_la": ("DB-DK", lambda tl: _sua(tl, "vi_sao", can_cu=["L5D-DK-99"]), "không có trong bảng quy tắc"),
    "doi_trang": ("DB-DK", lambda tl: _sua(tl, "vi_sao", loi=lambda s: s.replace("234", "235")), "không phải trang của mã"),
    "them_chac_chan": ("DB-DK", lambda tl: _sua(tl, "tra_loi", loi=lambda s: s.replace("nghiêng", "chắc chắn nghiêng")), "cụm cấm"),
    "bo_vi_sao": ("DB-DK", lambda tl: [e for e in tl if e["phan"] != "vi_sao"], "không có «Vì sao»"),
    "bo_trai_chieu": ("DT-GY", lambda tl: [e for e in tl if e["phan"] != "trai_chieu"], "không có lời gộp"),
    "bo_cau_nghich": ("DT-GY", lambda tl: [e for e in tl if e["phan"] != "cau_nghich"], "không có lời gộp"),
    "doi_huong": ("DB-DK", lambda tl: _sua(tl, "nen_lam", loi=lambda s: s.replace("Đông Bắc", "Tây Nam")), "khác bảng hướng"),
    "bo_giai_nghia": ("DB-DK", lambda tl: _sua(tl, "vi_sao", loi=lambda s: s.replace("chưa đủ sức", "")), "chưa giải nghĩa"),
    "bo_muc_chac": ("DB-DK", lambda tl: [e for e in tl if e["phan"] != "muc_chac"], "mức chắc"),
    "gio_khac": ("DT-GY", lambda tl: _sua(tl, "trai_chieu", loi=lambda s: s + " Nên hỏi lại vào một giờ khác."), "cụm cấm"),
}


@pytest.mark.parametrize("ten", SAI)
def test_ca_co_y_sai(ca, ten):
    muc, lam, mong = SAI[ten]
    ld = ca[muc]
    assert _kiem(ld, muc) == []
    loi = _kiem(ld, muc, lam(ld["loi_luan"]["tra_loi"]))
    assert any(mong in e for e in loi), (ten, loi)


def test_sinh_lai_dung_chu(ca):
    """Sinh lại từ cùng đầu vào ra đúng chữ; sửa tay một chữ không chạm mã, trang, từ cấm vẫn bị bắt."""
    goc = _tl(*CA4)
    assert _kiem(ca["DB-DK"], "DB-DK", goc=goc) == []
    sai = _sua(goc, "tra_loi", loi=lambda s: s.replace("nghiêng về", "rất"))
    assert any("sinh lại" in e for e in _kiem(ca["DB-DK"], "DB-DK", sai, goc))


def test_xin_nhap_chi_khi_doi_duoc_ket_luan(monkeypatch):
    """MP-QC chưa có năm sinh: có năm sinh đổi được kết luận → xin. Ca cố ý sai: mọi giá trị đều cho cùng câu áp → không được xin."""
    t = "2027-02-21T09:15:00+07:00"
    assert [e["khoa"] for e in _tl("MP-QC", t) if e["phan"] == "doi_ket_luan"] == ["nien_menh"]
    ng = {_luan("MP-QC", t, nien_menh=x)["loi_luan"]["nghieng"] for x in ("甲子", "丙寅", "庚午", "壬申")}
    assert ng - {_luan("MP-QC", t)["loi_luan"]["nghieng"]}
    goc = TL.o_nhap_doi_ket_luan

    def khong_doi(v, *a, **k):
        v.thu = {x: (lambda: iter([v.ap])) for x in (v.thu or {})}
        return goc(v, *a, **k)
    monkeypatch.setattr(TL, "o_nhap_doi_ket_luan", khong_doi)
    assert not [e for e in _tl("MP-QC", t) if e["phan"] == "doi_ket_luan"]


# ---------------------------------------------------------------- lời «vì»

def test_vi_noi_ca_dieu_kien_loai_tru():
    """DT-ZR «không được thăng» áp vì THIẾU bên nâng đỡ. Bỏ điều kiện loại trừ thì lý do chỉ còn toàn dấu hiệu tốt (lỗi đã gặp khi viết)."""
    vs, = _phan(_tl("DT-ZR", "2027-05-24T08:15:00+07:00"), "vi_sao")
    assert "mà không thấy ô của" in vs and "không được thăng chức" in vs


def test_vi_chua_co_loi_thi_ca_cau_chua_phu():
    ten = VDK.TenBen(lambda x: "bạn" if x == "A" else "người kia", {"A": 1, "B": 1})
    ng = VDK.NguCanhVi("PB", ten, lambda dk: True, lambda x: (), lambda p: "休")
    assert ng.va([("sinh", "A", "B")]) == "ô của bạn {sinh} ô của người kia"
    assert ng.va([("sinh", "A", "B"), ("gia", "A", "B")]) is None            # loại chưa có lời
    assert ng.va([("sinh", "A", "B"), ("khong_co", ("gia", "A", "B"))]) is None
    assert ng.va([("sinh", "A", "B"), ("khong_co", ("khac", "B", "A"))]) == (
        "ô của bạn {sinh} ô của người kia, mà không thấy ô của người kia {khac} ô của bạn")


def test_tu_dien_moi_tu_co_trang():
    """Dòng từ điển nào chưa có trang thì chưa dùng (thiết kế mục 4). Ca cố ý sai: mã không có trong bảng nguồn."""
    def thieu(bang):
        return [(k, he) for k, (_, _, ma, _) in bang.items() for he, m in ma.items() if m not in NGUON_QUY_TAC or not TL.trang_cua(m)]
    assert thieu(VDK.TU_DIEN) == []
    assert thieu(dict(VDK.TU_DIEN, sai=("x", "y", {"PB": "L5-QU-99"}, "x"))) == [("sai", "PB")]


# ---------------------------------------------------------------- mức chắc, mẫu mới

def _nhom(cat=(), hung=(), hh=(), phu_hung=()):
    return {"cat": {"chinh": list(cat), "phu": []}, "hung": {"chinh": list(hung), "phu": list(phu_hung)},
            "hon_hop": {"chinh": list(hh), "phu": []}}


@pytest.mark.parametrize("ng, bac, nhom, cb, cho, huong, mong", [
    ("tot", "chinh", _nhom(cat=[1]), False, False, [], "cao"),
    ("tot", "chinh", _nhom(cat=[1]), True, False, [], "vua"),
    ("tot", "chinh", _nhom(cat=[1]), False, True, [], "vua"),
    ("tot", "chinh", _nhom(cat=[1], phu_hung=[2]), False, False, [], "vua"),
    ("xau", "chinh", _nhom(hung=[1]), False, False, [8], "vua"),
    ("lan", "chinh", _nhom(cat=[1], hung=[2]), False, False, [], "thap"),
    ("lan", "chinh", _nhom(hh=[1]), False, False, [], "vua"),
    ("xau", "phu", _nhom(phu_hung=[1]), False, False, [], "thap"),
    ("chua_ro", "phu", _nhom(), False, False, [], None)])
def test_muc_chac(ng, bac, nhom, cb, cho, huong, mong):
    assert TL.muc_chac(ng, bac, nhom, cb, cho, huong) == mong


def test_mau_moi_da_khai_va_ghi_nguon_duyet():
    for ma in ("LL-MC-01", "LL-KN-01"):
        assert "anh Dũng duyệt 23/12/2026" in LL.MAU[ma]
    assert set(TL.LOI_GON) <= set(NHAN_CAU)
    assert set(TL.HANH_DONG) <= set(MUC_PB) | set(MUC_DB) | set(MUC_MP)


def _luan_o_ban_chep(goc: Path) -> subprocess.CompletedProcess:
    lenh = ("from kmdg import xuat_json as X; T = '2027-02-21T09:15:00+07:00'; "
            "[print(len(f(T, m)['luan_doan']['loi_luan']['tra_loi'])) for f, m in ((X.lap_luan_doan_json, 'DT-GY'), "
            "(X.lap_luan_doan_muc_chuyen_ban_json, 'DB-DK'), (X.lap_luan_doan_muc_minh_phap_json, 'MP-QC'))]")
    return subprocess.run([sys.executable, "-c", lenh], cwd=goc, capture_output=True, text=True, encoding="utf-8")


@pytest.mark.slow
def test_chay_duoc_khi_chi_co_thu_muc_kmdg(tmp_path):
    """Web chỉ chép `kmdg/`, không có `quy-tac/` (GHEP_WEB mục 3 điều 5): lúc chạy không được kéo theo mô-đun đọc tệp (suy_dien đọc CSV
    lúc nạp — đã gặp 23/12/2026). Ca cố ý sai: vi_dieu_kien mượn bảng từ suy_dien → phải hỏng."""
    shutil.copytree(Path(TL.__file__).parent, tmp_path / "kmdg", ignore=shutil.ignore_patterns("__pycache__"))
    r = _luan_o_ban_chep(tmp_path)
    assert r.returncode == 0 and len(r.stdout.split()) == 3, r.stderr[-600:]
    f = tmp_path / "kmdg" / "vi_dieu_kien.py"
    f.write_text(f.read_text(encoding="utf-8").replace("from .co_so import VO_KHI", "from .suy_dien import VO_KHI"), encoding="utf-8")
    assert "cuc_tinh_vai.csv" in _luan_o_ban_chep(tmp_path).stderr


# ---------------------------------------------------------------- phần nhìn thấy ngay (Thủy Còi quyết 23/12/2026)

def _nn(ld, phan):
    return [e["loi"] for e in ld["loi_luan"]["nhin_ngay"] if e["phan"] == phan]


def test_nhin_ngay_ba_ca_mau(ca):
    """Kết quả, nên làm, điều trái chiều bằng lời thường; chữ sách và trang nằm ở `tra_loi`."""
    assert _nn(ca["DB-GZ"], "ket_qua")[0] == "Có khả năng được việc, nếu bạn cố gắng."
    assert _nn(ca["DB-GZ"], "ket_qua")[1] == "Sách nói khá rõ, còn điểm cần lưu ý (đây không phải tỷ lệ việc xảy ra)."
    tc, = _nn(ca["DB-GZ"], "trai_chieu")
    assert "không phải nhận xét về người thật" in tc and "độc ác" not in tc          # hai lời để ở phần bấm mở
    assert "độc ác" in " ".join(_phan(ca["DB-GZ"]["loi_luan"]["tra_loi"], "trai_chieu"))
    assert _nn(ca["DT-GY"], "ket_qua")[0] == ("Đi gặp lúc này không lợi, nên hoãn nếu được. Còn người ta có giúp hay không thì sách chưa "
                                              "kết luận được.")
    assert _nn(ca["DT-GY"], "nen_lam")[0].startswith("Đi hướng nào cũng kém lợi; kém nhất")          # câu đầu đã khuyên hoãn thì không lặp
    assert "hoãn" not in " ".join(_nn(ca["DT-GY"], "nen_lam") + _phan(ca["DT-GY"]["loi_luan"]["tra_loi"], "nen_lam")).lower()
    assert _nn(ca["DB-DK"], "ket_qua")[0] == "Vay lúc này nghiêng về không thành; chưa nên đi hỏi."
    for ld in ca.values():
        assert TL.kiem_nhin_ngay(ld["loi_luan"], ld["goi_y_huong"]) == [] and TL.so_chu(ld["loi_luan"]["nhin_ngay"]) <= 125


NN_SAI = {
    "chu_chuyen_mon": ("DB-DK", lambda n: _sua(n, "ket_qua", loi=lambda s: s + " Ô của bên cho vay đang “trống”."), "chữ chuyên môn"),
    "co_trang": ("DB-DK", lambda n: _sua(n, "ket_qua", loi=lambda s: s + " (Thần Kỳ Chi Môn tr. 234)"), "chữ chuyên môn"),
    "ma_ngoai_ve": ("DB-DK", lambda n: _sua(n, "ket_qua", can_cu=["L5D-DK-01"]), "mã không của vế nào"),
    "giau_trai_chieu": ("DB-GZ", lambda n: [e for e in n if e["phan"] != "trai_chieu"], "giấu điều trái chiều"),
    "bo_do_ro": ("DB-GZ", lambda n: [e for e in n if "Sách nói" not in e["loi"]], "rõ ở mức nào"),
    "doi_huong": ("DB-DK", lambda n: _sua(n, "nen_lam", loi=lambda s: s.replace("Đông Bắc", "Tây Nam")), "khác bảng hướng"),
    "them_y_moc": ("DT-GY", lambda n: _sua(n, "nen_lam", loi=lambda s: s + " Lời này không cho mốc hoãn."), "cụm cấm"),
    "them_y_loi_thuan": ("DT-GY", lambda n: _sua(n, "nen_lam", loi=lambda s: s + " Đừng lấy lời thuận làm lý do đi ngay."), "cụm cấm"),
}


@pytest.mark.parametrize("ten", NN_SAI)
def test_nhin_ngay_ca_co_y_sai(ca, ten):
    muc, lam, mong = NN_SAI[ten]
    loi = _kiem(ca[muc], muc, nn=lam(ca[muc]["loi_luan"]["nhin_ngay"]))
    assert any(mong in e for e in loi), (ten, loi)


def test_nghia_thuong_khong_con_chu_chuyen_mon():
    """Mọi nghĩa câu dùng được ở phần nhìn thấy ngay đều sạch sau khi đổi. Ca cố ý sai: chưa đổi thì còn."""
    def con(f):
        return [k for k, v in NHAN_CAU.items() if TL.CHUYEN_MON.search(f(k, v[3]))]
    assert con(lambda k, s: TL._thg(TL.NGHIA_THUONG.get(k, s))) == []
    assert "DT-ZR-05" in con(lambda k, s: s) and "DT-GY-01" in con(lambda k, s: s)
    assert set(TL.NGHIA_THUONG) <= set(NHAN_CAU)


@pytest.mark.parametrize("t", ["2027-04-17T16:15", "2027-06-18T19:15", "2027-02-05T07:15"])
def test_trai_chieu_theo_huong_khong_tron_loi_cua_huong_khac(t):
    """DB-DK 20/03/2027 08:15 từng gán câu của hướng này cho hướng kia: mỗi hướng phải đứng cạnh đúng câu của nó."""
    ld = _luan("DB-DK", t + ":00+07:00")
    tc = next(e for e in ld["loi_luan"]["tra_loi"] if e["phan"] == "trai_chieu" and "huong" in e)
    for h in ld["goi_y_huong"]["huong"]:
        if h["cung"] in tc["huong"]["nen"] + tc["huong"]["do"]:
            nghia = [NHAN_CAU[y["ma"]][3].lower() for y in h["ly_do"] if y["ma"].startswith("L5D-DK")]
            doan = re.findall(rf"Hướng {TL.HUONG_NGAN[h['cung']]}: ([^.]*)", tc["loi"])
            assert nghia and len(doan) == 1 and re.findall("«(.*?)»", doan[0].lower()) == [TL._nhe(x) for x in nghia], (h["cung"], nghia, doan)


# ---------------------------------------------------------------- Duet soát PR 4 (23/12/2026): lời không được nói ngược
# Bốn phép thử dưới đây viết chữ mong đợi bằng tay, không lấy từ mã ghép: đảo nghĩa ở mã ghép thì phải trượt.

CHU_CO_DINH = {
    "NGHIA_THUONG": {
        "DT-ZR-05": "Không được thăng chức", "DT-HH-05": "Nguồn lợi hướng về bạn, thuận", "DT-HH-06": "Nguồn lợi chưa hướng về bạn",
        "L5D-HN-09": "Theo năm sinh, bên nam nâng đỡ bên nữ", "L5D-HN-10": "Theo năm sinh, bên nữ nâng đỡ bên nam",
        "L5D-HN-11": "Theo năm sinh, bên nam lấn át bên nữ", "L5D-HN-12": "Theo năm sinh, bên nữ lấn át bên nam",
        "L5D-HN-13": "Theo năm sinh, hai bên hòa nhau", "L5M-DT-21:比和": "Bạn và người phân xử hòa nhau",
        "DT-VC-美格克": "Thế đẹp mà bị lấn át thì giảm giá trị", "DT-VC-美格克-两": "Bị lấn át hai lần thì cái xấu càng nặng",
        "DT-DF-04": "Đi sẽ bị thiệt hại", "L5M-DT-17:景门:旺相": "Việc giấy tờ thuận, dễ thành",
        "DT-VC-丁壬-伤杜": "Tuy hợp nhưng vướng bế tắc, thiệt hại, không dùng được",
        "DT-VC-庚符": "Phải tránh những thế lấn át mình, nếu không sẽ bất lợi",
        "DT-VS-乙符使-惊开": "Gặp thế lấn át thì sức giảm nửa, nhưng quân chủ vẫn không họa"},
    "LOI_GON": {"L5D-GZ-03": "Có khả năng được việc, nếu bạn cố gắng", "L5D-DK-03": "Vay lúc này nghiêng về không thành"},
    "MUC_NGAY": {"cao": "Sách nói rõ, chỉ một chiều", "vua": "Sách nói khá rõ, còn điểm cần lưu ý",
                 "vua_cho": "Sách nói khá rõ, nhưng kết luận mới là tạm", "vua_hai_ve": "Sách nói khá rõ, nhưng nói cả hai mặt",
                 "vua_nhap": "Sách nói khá rõ, còn câu sách phụ thuộc điều bạn chưa cho biết",
                 "thap_hai_phu": "Sách nói chưa rõ, vì chỉ có lời phụ và hai lời ấy trái nhau",
                 "thap": "Sách nói chưa rõ, vì hai lời trái nhau", "thap_phu": "Sách nói chưa rõ, vì chỉ có lời phụ"},
    "MUC_CHAC": {"cao": "Sách nói rõ, vì mọi câu cùng một chiều", "vua": "Sách nói khá rõ, nghiêng một chiều nhưng còn điểm trái hoặc cảnh báo",
                 "vua_cho": "Sách nói khá rõ, một chiều nhưng còn câu sách máy chưa xét được",
                 "vua_hai_ve": "Sách nói khá rõ, nhưng chính câu sách nói cả hai mặt",
                 "vua_nhap": "Sách nói khá rõ, một chiều nhưng còn câu sách phụ thuộc điều bạn chưa cho biết",
                 "thap_hai_phu": "Sách nói chưa rõ, vì chỉ có câu sách phụ và các câu ấy trái nhau",
                 "thap": "Sách nói chưa rõ, vì lời sách trái nhau", "thap_phu": "Sách nói chưa rõ, vì chỉ có câu sách phụ"},
    "TOAN_BAN": {
        "L4D-HC-24": ("chủ động làm trước, đừng ngồi chờ, vì lúc này lợi cho bên chủ động; việc nhanh nhưng dễ trắc trở, phải làm đi làm lại",
                      "nhanh nhưng dễ trắc trở, lợi bên chủ động",
                      "Chủ động làm trước, đừng ngồi chờ; việc có thể nhanh nhưng dễ trắc trở, phải làm lại",
                      "bên chủ động lợi hơn; việc nhanh nhưng dễ trắc trở, phải làm đi làm lại", "bên chủ động lợi hơn; việc nhanh nhưng dễ phải làm lại"),
        "L4D-HC-23": ("đừng vội, vì lúc này lợi cho bên ở yên; việc tiến triển chậm", "chậm, lợi bên ở yên", "Đừng vội; việc tiến triển chậm",
                      "bên ở yên lợi hơn; việc tiến triển chậm", "bên ở yên lợi hơn; việc tiến triển chậm")},
}


@pytest.mark.parametrize("bang", CHU_CO_DINH)
def test_bang_chu_co_dinh(bang):
    """Bảng mã câu → lời: đổi một chữ («Không được thăng» → «Được thăng», «thấp» → «cao») phải sửa cả bảng tay này, có người đọc lại."""
    assert getattr(TL, bang) == CHU_CO_DINH[bang]


@pytest.mark.parametrize("ng, dung, sai", [
    ("tot", "Nghiêng về thuận: vay được tiền.", "Nghiêng về không thuận: vay được tiền."),
    ("xau", "Nghiêng về không thuận: đi bất lợi.", "Nghiêng về thuận: đi bất lợi."),
    ("tot", "Có khả năng được việc, nếu bạn cố gắng.", "Vay lúc này nghiêng về không thành."),
    ("xau", "Vay lúc này nghiêng về không thành; chưa nên đi hỏi.", "Có khả năng được việc, nếu bạn cố gắng."),
    ("lan", "Việc bạn hỏi thì lúc này chưa kết luận được.", "Nghiêng về thuận: bán hàng có lãi."),
    ("chua_ro", "Chưa trả lời được vì sách cần biết năm sinh.", "Nghiêng về không thuận: đi bất lợi.")])
def test_chu_mo_dau_khop_chieu_nghieng(ng, dung, sai):
    """Phép kiểm này chạy ở mọi lượt quét (kiem_tra_loi, kiem_nhin_ngay)."""
    assert TL._kiem_mo_dau(ng, dung) == [] and TL._kiem_mo_dau(ng, sai)


HUONG_THU = {
    "nen": ({"nen": [7], "do": [], "tranh": [3, 8]}, "Nếu phải đi: nơi đến ở hướng Tây (tính từ chỗ bạn xuất phát) thì nên đi; ở Đông và Đông Bắc thì nên tránh.",
            ["Nếu phải đi: nơi đến ở hướng Tây (tính từ chỗ bạn xuất phát) thì nên tránh; ở Đông và Đông Bắc thì nên đi.",
             "Nếu phải đi: nơi đến ở hướng Tây (tính từ chỗ bạn xuất phát) thì nên đi; ở Đông thì nên tránh.",
             "Nếu phải đi: nơi đến ở hướng Tây và Đông (tính từ chỗ bạn xuất phát) thì nên đi; ở Đông Bắc thì nên tránh."]),
    "gop": ({"nen": [9], "do": [], "tranh": [1, 2, 3, 4, 7, 8]},
            "Đi đâu cũng kém lợi; nếu buộc phải đi thì hướng Nam (tính từ chỗ bạn xuất phát) là hướng sách xếp thuận; sáu hướng khác nên tránh, xem bảng hướng.",
            ["Đi đâu cũng kém lợi; nếu buộc phải đi thì hướng Bắc (tính từ chỗ bạn xuất phát) là hướng sách xếp thuận; sáu hướng khác nên tránh, xem bảng hướng.",
             "Đi đâu cũng kém lợi; nếu buộc phải đi thì hướng Nam (tính từ chỗ bạn xuất phát) là hướng sách xếp thuận; năm hướng khác nên tránh, xem bảng hướng."]),
    "do": ({"nen": [], "do": [4], "tranh": [6, 7]},
           "Nếu phải đi, hướng Đông Nam (tính từ chỗ bạn xuất phát) đỡ hơn các hướng khác, nhưng sách vẫn nói đi hướng này bất lợi; tránh Tây Bắc và Tây.",
           ["Nếu phải đi, hướng Tây (tính từ chỗ bạn xuất phát) đỡ hơn các hướng khác, nhưng sách vẫn nói đi hướng này bất lợi; tránh Tây Bắc và Đông Nam."]),
    "ca_tam": ({"nen": [], "do": [], "tranh": [1, 2, 3, 4, 6, 7, 8, 9]}, "Xét riêng hướng đi thì sách xếp cả tám hướng vào loại nên tránh.",
               ["Xét riêng hướng đi thì sách xếp cả bảy hướng vào loại nên tránh."]),
}


@pytest.mark.parametrize("ten", HUONG_THU)
def test_ten_huong_dung_bang_tap_nen_va_tap_tranh(ten):
    """Tên đứng cạnh «nên đi» / «nên tránh» đúng bằng tập hướng; đảo, thiếu, thừa đều trượt. Chạy ở mọi lượt quét (_kiem_huong)."""
    h, dung, sai = HUONG_THU[ten]
    assert TL._kiem_ten_huong(h, dung) == []
    for s in sai:
        assert TL._kiem_ten_huong(h, s), s


def _ngu_canh(he, dung=lambda dk: True):
    ten = VDK.TenBen(lambda x: {"A": "bạn", "B": "người kia"}[x], {"A": 1, "B": 1})
    o = type("O", (), {"cung": 9, "doi_tuong": "mon:休"})()
    return VDK.NguCanhVi(he, ten, dung, lambda x: (o,), lambda p: "休")


A_SINH_B, A_KHAC_B = "ô của bạn {sinh} ô của người kia", "ô của bạn {khac} ô của người kia"
NGANG_AB, CHUNG_AB = "ô của bạn và ô của người kia {ngang}", "ô của bạn và ô của người kia là một"
MANH_A, YEU_A, TRONG_A = "ô của bạn {manh}", "ô của bạn {yeu}", "ô của bạn {trong}"
LOI_TUNG_LOAI = {
    "PB": [
        (("sinh", "A", "B"), A_SINH_B), (("khac", "A", "B"), A_KHAC_B), (("bi_khac", "A", "B"), "ô của người kia {khac} ô của bạn"),
        (("bi_hoa", "A", "B"), NGANG_AB), (("tuong_sinh", "A", "B"), A_SINH_B), (("xung", "A", "B"), "ô của bạn {xung} với ô của người kia"),
        (("dong_cung", "A", "B"), CHUNG_AB), (("khong", "A"), TRONG_A), (("mo", "A"), "ô của bạn {vui}"), (("kich_hinh", "A"), "ô của bạn {hinh}"),
        (("vuong", "A"), MANH_A), (("cung_vuong", "A"), MANH_A), (("suy", "A"), YEU_A), (("cung_suy", "A"), YEU_A),
        (("hanh_sinh", "A", "B"), "dấu hiệu của bạn {sinh} dấu hiệu của người kia"), (("hanh_khac", "A", "B"), "dấu hiệu của bạn {khac} dấu hiệu của người kia"),
        (("hanh_bi_hoa", "A", "B"), "dấu hiệu của bạn và dấu hiệu của người kia {ngang}"), (("cung_khac", "A"), "ô của bạn {khac} dấu hiệu của chính bạn"),
        (("khac_cung", "A"), "dấu hiệu của bạn {khac} ô nó đứng"), (("cung", "A", {9}), "bạn đứng ở ô phía Nam của bàn"),
        (("dac_ky", "A"), "ô của bạn có một {ky}"), (("cat_mon", "A"), "ô của bạn có {cua_tot}"), (("hung_mon", "A"), "ô của bạn có {cua_xau}"),
        (("cat_cach", "A"), "ô của bạn có {the_tot}"), (("hung_cach", "A"), "ô của bạn có {the_xau}"),
        (("ky_mon_cat_cach", "A"), "ô của bạn có đủ {ky}, {cua_tot} và {the_tot}"),
        (("than_xep", "A", "cat"), "ô của bạn có một vị thần sách xếp là tốt"), (("sao_xep", "A", "hung"), "ô của bạn có một ngôi sao sách xếp là xấu"),
        (("mon", "A", {"休"}), "ô của bạn có cửa Hưu"), (("la", "A", ("mon:休",)), "bạn đứng ở cửa Hưu"), (("ton_tai", "x", [("sinh", "A", "B")]), A_SINH_B),
        (("phuc_ngam",), "cả bàn {yen}"), (("phan_ngam",), "cả bàn {dao}"),
        (("noi", "A"), "ô của bạn ở phía trong bàn"), (("ngoai", "A"), "ô của bạn ở phía ngoài bàn")],
    "DB": [
        (("cung", "生", "A", "B"), A_SINH_B), (("cung", "克", "A", "B"), A_KHAC_B), (("cung", "同宫", "A", "B"), CHUNG_AB),
        (("cung_tt", "A", {"旺", "相"}), MANH_A), (("cung_tt", "A", {"休", "囚"}), YEU_A), (("tt", "A", {"入墓"}, "x", "x"), "ô của bạn {vui}"),
        (("tt", "A", {"反吟"}, "x", "x"), "bạn {dao}"), (("tt", "A", {"伏吟"}, "x", "x"), "bạn {yen}"),
        (("sao_vs", "A", {"旺", "相"}), MANH_A), (("mon_dd", "A", {"旺", "相"}), MANH_A), (("mon_dd", "A", {"休", "囚"}), YEU_A),
        (("xung", "A", "B"), "ô của bạn {xung} với ô của người kia"), (("dong_cung", "A", "B"), CHUNG_AB),
        (("hanh", "生", "A", "B"), "dấu hiệu của bạn {sinh} dấu hiệu của người kia"), (("hanh", "克", "A", "B"), "dấu hiệu của bạn {khac} dấu hiệu của người kia"),
        (("sao_o", "A", CAT_TINH), "ô của bạn có một ngôi sao sách xếp là tốt"), (("sao_o", "A", HUNG_TINH), "ô của bạn có một ngôi sao sách xếp là xấu"),
        (("cung_la", "A", {9}), "bạn đứng ở ô phía Nam của bàn"), (("xung_khac", "A", "B"), "ô của bạn {xung} với ô của người kia"),
        (("khong", "A"), TRONG_A), (("khong_gio", "A"), TRONG_A), (("khong_tru", "A"), TRONG_A),
        (("dac_ky", "A"), "ô của bạn có một {ky}"), (("cat_mon", "A"), "ô của bạn có {cua_tot}"), (("hung_mon", "A"), "ô của bạn có {cua_xau}"),
        (("cat_cach", "A"), "ô của bạn có {the_tot}"), (("hung_cach", "A"), "ô của bạn có {the_xau}"),
        (("cat_than", "A"), "ô của bạn có một vị thần sách xếp là tốt"), (("mon_o", "A", {"休"}), "ô của bạn có cửa Hưu"),
        (("noi", "A", "内盘"), "ô của bạn ở phía trong bàn"), (("noi", "A", "外盘"), "ô của bạn ở phía ngoài bàn"),
        (("viec", "tai_chuc", "x"), "bạn cho biết mình đang giữ chức"),
        (("phuc_ngam", ("sao", "mon")), "sao và cửa của cả bàn {yen}"), (("phan_ngam", ("sao", "mon")), "sao và cửa của cả bàn {dao}")],
}


@pytest.mark.parametrize("he", LOI_TUNG_LOAI)
def test_moi_loai_dieu_kien_dung_chu(he):
    """Mỗi loại điều kiện ít nhất một ca đúng chữ, gồm chiều (ai khắc ai, ai sinh ai) và mạnh / yếu. Thêm loại mới mà chưa có ca thì trượt."""
    assert {dk[0] for dk, _ in LOI_TUNG_LOAI[he]} == set(VDK.NOI_DIEU_KIEN[he])
    ng = _ngu_canh(he)
    assert [(dk, ng.mot(dk)) for dk, _ in LOI_TUNG_LOAI[he]] == LOI_TUNG_LOAI[he]


def test_dieu_kien_dung_mot_nua():
    """Chiều ngược khi chỉ một vế đúng: B sinh A thì không được nói A sinh B; chỉ cửa nằm yên thì không nói cả bàn (lỗi 5 của Duet)."""
    assert _ngu_canh("PB", lambda dk: dk == ("sinh", "B", "A")).mot(("tuong_sinh", "A", "B")) == "ô của người kia {sinh} ô của bạn"
    assert _ngu_canh("DB", lambda dk: dk[0] != "xung").mot(("xung_khac", "A", "B")) == A_KHAC_B
    assert _ngu_canh("DB", lambda dk: dk[0] != "cung").mot(("cung", "比和", "A", "B")) == NGANG_AB
    cua = _ngu_canh("DB", lambda dk: dk[1] == ("mon",))
    assert cua.mot(("phuc_ngam", ("sao", "mon"))) == "cửa của một phần bàn {yen}"
    assert _ngu_canh("DB", lambda dk: dk[1] == ("sao",)).mot(("phan_ngam", ("sao", "mon"))) == "sao của một phần bàn {dao}"
    assert _ngu_canh("DB", lambda dk: False).mot(("phan_ngam", ("sao", "mon"))) == "sao hoặc cửa của bàn {dao}"


def test_quan_he_nam_sinh_minh_phap_dung_chieu():
    mong = {"生命": "ô của X {sinh} ô năm sinh của bạn", "命生": "ô năm sinh của bạn {sinh} ô của X", "克命": "ô của X {khac} ô năm sinh của bạn",
            "命克": "ô năm sinh của bạn {khac} ô của X", "泄命": "ô năm sinh của bạn {sinh} ô của X", "受制命": "ô năm sinh của bạn {khac} ô của X",
            "比和": "ô của X và ô năm sinh của bạn {ngang}", "比合": "ô của X và ô năm sinh của bạn {ngang}"}
    assert set(mong) == set(VDK.QH_MENH)
    assert {k: VDK.vi_minh_phap(f"L5M-DT-01:{k}", "x", lambda _: "X", True) for k in mong} == mong
    assert [VDK.vi_minh_phap(f"L5M-DT-01:{k}", "x", lambda _: "X", True) for k in ("旺相", "休囚")] == ["ô của X {manh}", "ô của X {yeu}"]


def test_vang_nhieu_ve_tach_tung_kha_nang():
    """Điều kiện phủ định nhiều vế: mỗi khả năng một số, không ghép «và», «hay» lẫn nhau (Duet, NHẸ 13)."""
    ng = _ngu_canh("PB")
    hai = ("khong_co", ("hoac", [("va", [("cat_cach", "A"), ("sinh", "A", "B")]), ("va", [("cat_cach", "A"), ("bi_hoa", "A", "B")])]))
    assert ng.va([hai]) == ("không gặp trường hợp nào sau đây: (1) ô của bạn có {the_tot} và {sinh} ô của người kia; "
                            "(2) ô của bạn có {the_tot} và ô của bạn và ô của người kia {ngang}")
    assert ng.va([("khong_co", ("va", [("cat_cach", "A"), ("sinh", "A", "B")]))]) == "không thấy cùng lúc ô của bạn có {the_tot} và {sinh} ô của người kia"
    assert ng.va([("khong_co", ("hoac", [("cat_cach", "A"), ("khac", "A", "B")]))]) == f"không thấy ô của bạn có {{the_tot}} hay {A_KHAC_B}"


CA_DUET = [
    ("DT-SL", "2027-04-29T05:37", {}, "ket_qua", "Sách nói việc này nghiêng về thuận: đi đường bộ thuận lợi, tốt; nhưng riêng bạn lúc này thì nên "
     "hoãn nếu được."),
    ("DT-SL", "2027-04-29T05:37", {}, "nen_lam", "Đi đâu cũng kém lợi; nếu buộc phải đi thì hướng Nam (tính từ chỗ bạn xuất phát) là hướng "
     "sách xếp thuận; sáu hướng khác nên tránh, xem bảng hướng."),
    ("DT-FY", "2027-01-17T17:15", {}, "nen_lam", "Nếu phải đi, hướng Đông Nam (tính từ chỗ bạn xuất phát) đỡ hơn các hướng khác; sách có lời thuận cho việc này "
     "nhưng nói đi hướng này bất lợi; tránh Tây Bắc và Tây."),
    ("DT-FY", "2027-01-17T17:15", {}, "ket_qua", "Chưa trả lời được vì sách cần biết hướng bạn định đi (hoặc hướng của người, việc cần tìm)."),
    ("DB-CX", "2027-03-21T01:18", {}, "nen_lam", "Nếu phải đi, hướng Đông (tính từ chỗ bạn xuất phát) đỡ hơn các hướng sách nói là kém, dù sách có cả lời thuận lẫn "
     "điều xấu; tránh Tây Bắc và Đông Bắc; năm hướng sách không nói tới."),
    ("DT-NC", "2027-10-19T14:02", {}, "ket_qua", "Sách nói khá rõ, nhưng kết luận mới là tạm (đây không phải tỷ lệ việc xảy ra)."),
    ("DT-NC", "2027-10-19T14:02", {}, "ket_qua", "Kết luận này mới là tạm: còn 1 điều sách nêu mà máy chưa xét được."),
    ("DB-FK", "2027-11-11T23:14", {}, "ket_qua", "Lời chung cho lúc này: bên chủ động lợi hơn; việc nhanh nhưng dễ phải làm lại."),
    ("DB-MM", "2026-06-04T13:55", {}, "ket_qua", "Lời chung cho lúc này: bên chủ động lợi hơn; việc nhanh nhưng dễ phải làm lại."),
    ("DB-MM", "2026-06-04T13:55", {}, "trai_chieu", "Lời thuận: bán hàng có lãi. Lời nghịch: hàng không bán được. Sách không nói lời nào đúng hơn."),
    ("DB-DK", "2027-12-22T12:14", {}, "nen_lam", "Xét riêng hướng đi thì sách xếp cả tám hướng vào loại nên tránh."),
    ("DT-NY", "2026-07-20T07:18", {}, "nen_lam", "Hướng tìm trâu, bò, dê: lúc này sách không chỉ ra hướng nào."),
    ("MP-SS", "2027-05-01T18:45", {}, "doi_ket_luan", "Cho biết điều ấy thì có thể có kết luận."),
    ("MP-TT", "2028-07-22T09:52", {}, "doi_ket_luan", "Cho biết thêm năm sinh của người hỏi việc (thường là bạn) thì có thể có kết luận."),
]


@pytest.mark.parametrize("muc, t, k, phan, loi", CA_DUET, ids=[f"{c[0]}-{c[3]}-{i}" for i, c in enumerate(CA_DUET)])
def test_ca_duet_neu(muc, t, k, phan, loi):
    ld = _luan(muc, t + ":00+07:00", **k)
    assert loi in _nn(ld, phan), _nn(ld, phan)
    assert _kiem(ld, muc) == []


def test_chua_ket_luan_hoac_hai_chieu_thi_khong_ra_lenh():
    for muc, t in (("DB-FK", "2027-11-11T23:14"), ("DB-MM", "2026-06-04T13:55")):
        ld = _luan(muc, t + ":00+07:00")
        assert ld["loi_luan"]["nghieng"] in ("chua_ro", "lan")
        chu = " ".join(e["loi"] for k in ("nhin_ngay", "tra_loi") for e in ld["loi_luan"][k]).lower()
        assert "chủ động làm trước" not in chu and "đừng ngồi chờ" not in chu


def test_cap_cau_nguoc_nhau_khong_lot_chu_chuyen_mon():
    """DT-VC 24/07/2026 03:41: cặp câu đọc nguyên từng đưa chữ «khắc» lên phần nhìn ngay (quét ngẫu nhiên có nhập phía, 23/12/2026)."""
    ld = _luan("DT-VC", "2026-07-24T03:41:00+07:00", vai_ta="主")
    assert _kiem(ld, "DT-VC") == [] and "giảm giá trị" in " ".join(_nn(ld, "trai_chieu"))


def test_loi_theo_huong_cung_bo_chu_nhan():
    assert _kiem(_luan("DT-FY", "2026-05-17T23:48:00+07:00", huong=1), "DT-FY") == []


def test_vi_noi_dung_phan_dang_nam_yen_hoac_dao():
    tl = _tl("DB-XS", "2027-11-14T13:10:00+07:00")
    assert any("của một phần bàn sang phía đối diện" in s for s in _phan(tl, "cau_thuan")) and not any("Cả bàn sang" in e["loi"] for e in tl)


# ---------------------------------------------------------------- Gemini soát 4b38bce (23/12/2026)

def test_thuan_viec_ma_rieng_ban_nen_hoan_thi_tach_hai_y():
    """NẶNG 1: kết luận thuận không mang «chưa nên … lúc này» của kết luận xấu, độ rõ không nói «một chiều»."""
    for muc, t in (("DT-SL", "2027-01-05T07:15"), ("DT-JE", "2027-03-21T09:05"), ("DT-SL", "2027-04-29T05:37")):
        ld = _luan(muc, t + ":00+07:00")
        dau, ro = _nn(ld, "ket_qua")[:2]
        assert ld["loi_luan"]["nghieng"] == "tot" and dau.startswith("Sách nói việc này nghiêng về thuận: ")
        assert dau.endswith("; nhưng riêng bạn lúc này thì nên hoãn nếu được.") and "chưa nên" not in dau
        assert ro.startswith("Sách nói khá rõ") and "một chiều" not in " ".join(e["loi"] for e in ld["loi_luan"]["nhin_ngay"])


def test_huong_co_cau_xau_cua_viec_khong_duoc_khuyen():
    """NẶNG 2: DB-DK 18/06/2027 có Đông Bắc mang hai câu xấu của chính việc vay."""
    ld = _luan("DB-DK", "2027-06-18T19:15:00+07:00")
    nl, = _nn(ld, "nen_lam")
    assert "nên ở hướng" not in nl and "hướng Đông Bắc: sách có cả lời thuận lẫn lời xấu cho chính việc này; hướng Nam: " in nl


def test_huong_xau_cua_viec_khi_ket_luan_thuan_phai_noi_ra():
    """VỪA 1: DT-JE 21/03/2027 thuận, nhưng chọn hướng 1, 2, 3 thì kết luận đổi."""
    tc, = _nn(_luan("DT-JE", "2027-03-21T09:05:00+07:00"), "trai_chieu")
    assert tc.startswith("Nơi đến ở năm hướng (xem bảng hướng) thì sách có lời xấu cho chính việc này.")


def test_ngang_nhau_loi_thuong_khong_can_giai_nghia():
    """VỪA 3: «hai bên ngang nhau» trong câu sách là lời thường; «ô của A và ô của B ngang nhau» vẫn phải giải nghĩa."""
    assert _kiem(_luan("DT-SB", "2027-02-21T09:15:00+07:00"), "DT-SB") == []
    assert VDK.kiem_giai_nghia(["Hai bên ngang nhau, không phân thắng bại."], "DT-SB") == []
    assert VDK.kiem_giai_nghia(["Ô của bạn và ô của người kia ngang nhau."], "DT-SB")
    assert VDK.kiem_giai_nghia(["Ô của bạn và ô của người kia ngang nhau (cùng loại, không bên nào ép bên nào)."], "DT-SB") == []


def test_canh_bao_ca_ban_la_loai_la_thi_bao_loi():
    """Dấu hiệu cả bàn chưa có lời thường phải dừng lại, không im lặng bỏ qua."""
    assert TL._canh_bao_thuong("Bàn có dấu hiệu xấu chung, sách xếp vào dấu hiệu xấu cho cả bàn") == "có dấu hiệu xấu chung cho mọi việc"
    with pytest.raises(KeyError):
        TL._canh_bao_thuong("Bàn có dấu hiệu chưa ai khai")
