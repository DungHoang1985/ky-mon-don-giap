# -*- coding: utf-8 -*-
"""Khối `loi_luan.tra_loi` (kmdg/tra_loi.py, kmdg/vi_dieu_kien.py; thiết kế 23/12/2026 mục 5, anh Dũng duyệt khuôn 23/12/2026).

Máy không được thêm ý: mỗi vế có mã và trang đúng của mã, sinh lại phải ra đúng chữ, có kết luận thì có «Vì sao», cặp trái nhau có lời gộp,
hướng khớp bảng hướng, từ chuyên môn có giải nghĩa ở lần đầu, chỉ xin nhập khi có giá trị đổi được kết luận. Mỗi phép kiểm có ca cố ý sai.
"""
import copy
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
from kmdg.l5_duong_ban_dung_than import MUC as MUC_DB
from kmdg.l5_minh_phap_dung_than import MUC as MUC_MP
from kmdg.nguon_quy_tac import NGUON_QUY_TAC
from kmdg.nhan_cau_bang import NHAN_CAU

CA1 = ("DB-GZ", "2027-04-18T19:15:00+07:00")
CA2 = ("DT-GY", "2027-01-22T19:15:00+07:00")
CA4 = ("DB-DK", "2027-02-21T09:15:00+07:00")
GIO = ("2026-12-08T17:45:00+07:00", "2027-03-21T09:05:00+07:00", "2027-07-02T23:35:00+07:00")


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
    assert _phan(tl, "muc_chac")[0].startswith("Lời sách rõ ở mức vừa, vì")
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
    assert _phan(tl, "muc_chac") == ["Lời sách rõ ở mức thấp, vì lời sách trái nhau."]
    assert len(_phan(tl, "cau_thuan")) == len(_phan(tl, "cau_nghich")) == 1
    assert "chưa nên đi gặp lúc này" in _phan(tl, "trai_chieu")[0]   # câu đầu thắng
    assert any("xấu nhất là nơi đến ở hướng Đông Nam" in s for s in _phan(tl, "nen_lam"))
    assert any("Ra mắt người quyền quý" in s for s in _phan(tl, "nen_lam"))
    assert not _phan(tl, "doi_ket_luan")


def test_ca_4_vay_tien(ca):
    tl = ca["DB-DK"]["loi_luan"]["tra_loi"]
    assert _phan(tl, "tra_loi") == ["Vay lúc này nghiêng về không thành; chưa nên đi hỏi."]
    assert _phan(tl, "muc_chac")[0].startswith("Lời sách rõ ở mức vừa, vì")
    assert "“trống” (sách gọi vậy khi ô chưa đủ sức; không có nghĩa là hết tiền)" in _phan(tl, "vi_sao")[0]
    tc, = _phan(tl, "trai_chieu")
    assert "Đông Bắc là hướng duy nhất không phải tránh" in tc and tc.endswith("chưa nên đi hỏi lúc này.")
    nl, = _phan(tl, "nen_lam")
    assert "sách ghi: đi được nhưng không suôn sẻ" in nl and "bảy hướng còn lại đều nên tránh" in nl
    assert _phan(tl, "chi_tiet")[0].startswith("Nhanh hay chậm thì chưa rõ")
    assert not _phan(tl, "doi_ket_luan")


# ---------------------------------------------------------------- phép kiểm trên mọi mục

def _quet(muc_ds, monkeypatch):
    """Mọi mục × GIO: 0 lỗi; nghiêng tính lại ở tra_loi trùng nghiêng của lõi; ô xin nhập có giá trị đổi được kết luận."""
    monkeypatch.setattr(X, "them_viet", lambda x: x)   # Việt hóa JSON không đụng loi_luan, chiếm phần lớn thời gian
    goc_ghep, du = TL.ghep, []
    monkeypatch.setattr(TL, "ghep", lambda d: du.append(d) or goc_ghep(d))
    loi = []
    for muc in muc_ds:
        for t in GIO:
            ld = _luan(muc, t)
            loi += [f"{muc} {t}: {e}" for e in _kiem(ld, muc)]
            d = du[-1]
            if TL.chia_nhom(d.v.ap, d.ta)[2] != ld["loi_luan"]["nghieng"]:
                loi.append(f"{muc} {t}: nghiêng tính lại khác lõi")
    dai = [e for e in loi if "quá 110" in e]            # ngoài bộ 2.928 lượt: ca quá dài phải là ca đã biết, không được thêm
    assert {e.split()[0] for e in dai} <= {"DT-VS", "DB-XS"} and len(dai) <= 2, dai
    loi = [e for e in loi if e not in dai]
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
    assert _nn(ca["DB-GZ"], "ket_qua")[1].startswith("Lời sách rõ ở mức vừa")
    tc, = _nn(ca["DB-GZ"], "trai_chieu")
    assert "không phải nhận xét về người thật" in tc and "độc ác" not in tc          # hai lời để ở phần bấm mở
    assert "độc ác" in " ".join(_phan(ca["DB-GZ"]["loi_luan"]["tra_loi"], "trai_chieu"))
    assert _nn(ca["DT-GY"], "ket_qua")[0] == ("Đi gặp lúc này không lợi, nên hoãn nếu được. Còn người ta có giúp hay không thì sách chưa "
                                              "kết luận được.")
    assert _nn(ca["DT-GY"], "nen_lam")[0].startswith("Đi hướng nào cũng kém lợi; kém nhất")          # câu đầu đã khuyên hoãn thì không lặp
    assert "hoãn" not in " ".join(_nn(ca["DT-GY"], "nen_lam") + _phan(ca["DT-GY"]["loi_luan"]["tra_loi"], "nen_lam")).lower()
    assert _nn(ca["DB-DK"], "ket_qua")[0] == "Vay lúc này nghiêng về không thành; chưa nên đi hỏi."
    for ld in ca.values():
        assert TL.kiem_nhin_ngay(ld["loi_luan"], ld["goi_y_huong"]) == [] and TL.so_chu(ld["loi_luan"]["nhin_ngay"]) <= 110


NN_SAI = {
    "chu_chuyen_mon": ("DB-DK", lambda n: _sua(n, "ket_qua", loi=lambda s: s + " Ô của bên cho vay đang “trống”."), "chữ chuyên môn"),
    "co_trang": ("DB-DK", lambda n: _sua(n, "ket_qua", loi=lambda s: s + " (Thần Kỳ Chi Môn tr. 234)"), "chữ chuyên môn"),
    "qua_dai": ("DB-DK", lambda n: _sua(n, "ket_qua", loi=lambda s: s + " thêm" * 60), "quá 110"),
    "ma_ngoai_ve": ("DB-DK", lambda n: _sua(n, "ket_qua", can_cu=["L5D-DK-01"]), "mã không của vế nào"),
    "giau_trai_chieu": ("DB-GZ", lambda n: [e for e in n if e["phan"] != "trai_chieu"], "giấu điều trái chiều"),
    "bo_do_ro": ("DB-GZ", lambda n: [e for e in n if "Lời sách rõ" not in e["loi"]], "rõ ở mức nào"),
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
    """Mọi nghĩa câu dùng được ở phần nhìn thấy ngay (trừ mục quân sự, vận nước) đều sạch sau khi đổi. Ca cố ý sai: chưa đổi thì còn."""
    def con(f):
        return [k for k, v in NHAN_CAU.items() if not k.startswith(("DT-V", "DT-YQ", "L5M-DT-45")) and TL.CHUYEN_MON.search(f(k, v[3]))]
    assert con(lambda k, s: TL._thg(TL.NGHIA_THUONG.get(k, s))) == []
    assert "DT-ZR-05" in con(lambda k, s: s) and "DT-GY-01" in con(lambda k, s: s)
    assert set(TL.NGHIA_THUONG) <= set(NHAN_CAU)


def test_trai_chieu_theo_huong_khong_tron_loi_cua_huong_khac():
    """DB-DK 20/03/2027 08:15 từng gán câu của hướng này cho hướng kia: mỗi hướng phải đứng cạnh đúng câu của nó."""
    ld = _luan("DB-DK", "2027-04-17T16:15:00+07:00")
    tc = next(e for e in ld["loi_luan"]["tra_loi"] if e["phan"] == "trai_chieu" and "huong" in e)
    for h in ld["goi_y_huong"]["huong"]:
        if h["cung"] in tc["huong"]["nen"] + tc["huong"]["do"]:
            nghia = [NHAN_CAU[y["ma"]][3].lower() for y in h["ly_do"] if y["ma"].startswith("L5D-DK")]
            doan = next(x for x in tc["loi"].lower().split("đi: ", 1)[1].split("; ") if TL.HUONG_NGAN[h["cung"]].lower() in x.split(":")[0].replace(" và ", ", ").split(", "))
            assert nghia and nghia[0] in doan, (h["cung"], nghia, doan)
