# -*- coding: utf-8 -*-
"""Lượt LL-1 (ke-hoach/KE_HOACH_LOI_LUAN.md, tiêu chí A2): mọi câu ba hệ có nhãn hợp lệ, mọi (mục, vai) có tên lời thường,
mọi mục có chế độ hướng; mã sinh khớp bảng gốc quy-tac/*.csv; các ca cố ý sai phải trượt."""
import importlib.util
from pathlib import Path

from kmdg import nhan_cau as N
from kmdg.l5_dung_than import MUC

GOC = Path(__file__).resolve().parents[1]


def _cong_cu():
    spec = importlib.util.spec_from_file_location("sinh_nhan_cau", GOC / "cong_cu" / "sinh_nhan_cau.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def test_ba_bang_du_va_hop_le():
    """Cả ba hệ: Phi Bàn (DT-), Dương Bàn (DB-, câu L5D-), Minh Pháp (MP-/XY-, câu "quy tắc:nhãn")."""
    loi = N.kiem_bang(N.khung_ba_he())
    assert not loi, loi[:20]


def test_khung_ba_he_du_206_muc():
    k = N.khung_ba_he()
    assert len(k) == 206   # bước 4 (3h): thêm mục DB-PQ «phái ai đi»
    assert {m[:2] for m in k} == {"DT", "DB", "MP", "XY"}


def test_bang_ma_khop_csv():
    """kmdg/nhan_cau_bang.py phải đúng là bản sinh từ CSV (sửa CSV mà quên chạy cong_cu/sinh_nhan_cau.py thì trượt)."""
    cc = _cong_cu()
    assert (GOC / "kmdg" / "nhan_cau_bang.py").read_bytes() == cc.van_ban(*cc.bang_tu_csv()).encode("utf-8")


def test_ca_co_y_sai_phai_truot():
    K = N.khung_ba_he()
    for tien_to in ("L5D-", "L5M-"):                    # Dương Bàn, Minh Pháp: xóa một nhãn phải trượt
        nhan = dict(N.NHAN_CAU)
        ma = next(k for k in nhan if k.startswith(tien_to))
        nhan.pop(ma)
        assert any(ma in x and "thiếu nhãn" in x for x in N.kiem_bang(K, nhan=nhan))
    cd = dict(N.CHE_DO_HUONG)
    cd.pop("MP-TW")
    assert any("MP-TW" in x for x in N.kiem_bang(K, che_do=cd))
    nhan = dict(N.NHAN_CAU)
    ma = next(iter(nhan))
    nhan.pop(ma)
    assert any(ma in x and "thiếu nhãn" in x for x in N.kiem_bang(K, nhan=nhan))
    nhan = dict(N.NHAN_CAU)
    tc, ph, md, _ = nhan[ma]
    nhan[ma] = (tc, ph, md, "Gặp được người mon:休")
    assert any("chuỗi máy" in x for x in N.kiem_bang(K, nhan=nhan))
    nhan[ma] = (tc, ph, md, "Hưu môn tốt")
    assert any("thuật ngữ" in x for x in N.kiem_bang(K, nhan=nhan))
    nhan[ma] = ("tot", ph, md, "Việc thành")
    assert any("giá trị sai" in x for x in N.kiem_bang(K, nhan=nhan))
    vai = dict(N.TEN_VAI)
    k = next(iter(vai))
    vai.pop(k)
    assert any("thiếu tên" in x for x in N.kiem_bang(K, ten_vai=vai))
    cd = dict(N.CHE_DO_HUONG)
    cd.pop(next(iter(cd)))
    assert any("thiếu chế độ hướng" in x for x in N.kiem_bang(K, che_do=cd))


def test_chu_hien_thi_bat_chuoi_may():
    for s in ("tru:giờ@thiên", "phương mon ∈ Hưu môn", "cung:7", "câu DT-GY-04", "L3-VS-01", "Hưu 休", "('mon', 'x')"):
        assert N.loi_chu_hien_thi(s), s
    for s in ("Nên đi hướng Tây Nam (Khôn).", "Việc cầu được như ý", "Bên khách thắng: 2 trên 3."):
        assert not N.loi_chu_hien_thi(s), s
