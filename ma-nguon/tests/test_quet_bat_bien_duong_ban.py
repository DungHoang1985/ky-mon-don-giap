# -*- coding: utf-8 -*-
"""Test của cong_cu/quet_bat_bien_duong_ban.py. Mỗi phép kiểm có một ca cố ý sai để chứng minh nó biết trượt:
số đo sai, bàn bị sửa, dòng quy tắc bịa, hàm luận đoán không chặn Phi Bàn."""
import sys
from dataclasses import replace
from pathlib import Path
from types import SimpleNamespace

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from cong_cu import quet_bat_bien_duong_ban as Q  # noqa: E402
from kmdg.l5_duong_ban_yeu_to import NguCanhDB  # noqa: E402

BO_TRU = ("乙亥", "壬午", "癸酉")


def _tim_ban(dieu_kien, toi_da=1080):
    for i in range(toi_da):
        if dieu_kien(Q.tu_tinh(Q.ban_thu(i))):
            return i
    raise AssertionError("không tìm được bàn mẫu")


def _doi_o(ban, p1, p2, truong):
    """Bàn mới: đổi giá trị `truong` của hai cung p1, p2 (bàn bị sửa)."""
    o = dict(ban.o)
    a, b = getattr(o[p1], truong), getattr(o[p2], truong)
    o[p1], o[p2] = replace(o[p1], **{truong: b}), replace(o[p2], **{truong: a})
    return replace(ban, o=o)


# ---------------------------------------------------------------- nhóm 1
def test_thong_ke_bang_so_do_dung_va_sai():
    tk = Q.thong_ke([Q.tu_tinh(Q.ban_thu(i)) for i in range(0, 1080, 90)])
    assert tk["ngam"]["tong"] == 12
    # ca cố ý sai: kỳ vọng của 1.080 bàn không thể khớp tập con → phải báo lệch
    assert Q.kiem_thong_ke(tk)
    # ca đúng: kỳ vọng lấy chính số đo → không lệch
    ok = Q.kiem_thong_ke(tk, ky_vong_ngam=tk["ngam"] | {"tong": 12}, ky_vong_buc=tk["buc"])
    assert ok == []
    # ca cố ý sai: một số bị lệch 1
    sai = {"ngam": {**tk["ngam"], "sao_phuc": tk["ngam"]["sao_phuc"] + 1}, "buc": tk["buc"]}
    assert Q.kiem_thong_ke(sai, ky_vong_ngam=tk["ngam"], ky_vong_buc=tk["buc"]) == [("sao_phuc", tk["ngam"]["sao_phuc"] + 1, tk["ngam"]["sao_phuc"])]
    sai_buc = {"ngam": tk["ngam"], "buc": {**tk["buc"], 7: 1}}
    assert Q.kiem_thong_ke(sai_buc, ky_vong_ngam=tk["ngam"], ky_vong_buc=tk["buc"]) == [("mon_buc_7_cung", 1, 0)]


def test_tu_tinh_biet_phuc_ngam_va_bat_ban_sua():
    i = _tim_ban(lambda t: t["ban_sao_phuc"])
    ban = Q.ban_thu(i)
    assert Q.tu_tinh(ban)["ban_sao_phuc"]
    sua = _doi_o(ban, 1, 3, "thien_sao")   # đổi sao hai cung → hết phục ngâm sao
    assert not Q.tu_tinh(sua)["ban_sao_phuc"]
    assert Q.tu_tinh(sua)["sao_phuc"] != Q.tu_tinh(ban)["sao_phuc"]


# ---------------------------------------------------------------- nhóm 2
def test_hop_le_dat_va_bat_ban_sua():
    for i in range(0, 1080, 77):
        assert Q.kiem_hop_le(Q.ban_thu(i)) == []
    ban = Q.ban_thu(5)
    # ca sai: hai cung cùng môn
    o = dict(ban.o)
    o[1] = replace(o[1], mon=o[8].mon)
    assert any("môn" in l for l in Q.kiem_hop_le(replace(ban, o=o)))
    # ca sai: thiên can lặp (mất một can của địa bàn)
    o = dict(ban.o)
    o[3] = replace(o[3], thien_can=o[8].thien_can)
    assert any("thiên can" in l for l in Q.kiem_hop_le(replace(ban, o=o)))
    # ca sai: hai thần trùng
    o = dict(ban.o)
    o[4] = replace(o[4], thien_than=o[6].thien_than)
    assert any("thần" in l for l in Q.kiem_hop_le(replace(ban, o=o)))
    # ca sai: sao trùng
    o = dict(ban.o)
    o[7] = replace(o[7], thien_sao=o[9].thien_sao)
    assert any("sao" in l for l in Q.kiem_hop_le(replace(ban, o=o)))


def test_so_nhan_may_khop_va_bat_ban_sua():
    for i in (0, 1, 200, 555, 1079):
        ban = Q.ban_thu(i)
        assert Q.so_nhan_may(ban, NguCanhDB(ban, *BO_TRU)) == []
    # ca cố ý sai: máy dựng nhãn từ bàn thật, nhưng "bàn" đem tự tính bị đổi → phải báo lệch ở bàn có phục ngâm sao
    i = _tim_ban(lambda t: t["ban_sao_phuc"])
    ban = Q.ban_thu(i)
    nc = NguCanhDB(ban, *BO_TRU)
    assert Q.so_nhan_may(_doi_o(ban, 1, 3, "thien_sao"), nc)
    # ca cố ý sai: đổi môn hai cung → lệch 门迫 hoặc môn phục / phản ngâm
    j = _tim_ban(lambda t: t["ban_mon_phuc"])
    ban2 = Q.ban_thu(j)
    assert Q.so_nhan_may(_doi_o(ban2, 8, 4, "mon"), NguCanhDB(ban2, *BO_TRU))


@pytest.mark.slow
def test_quet_nhom_1_2_dung_1080_ban():
    kq = Q.quet_nhom_1_2()
    assert kq["so_ban"] == 1080
    assert Q.kiem_thong_ke(kq["tk"]) == []
    assert kq["loi_hop_le"] == [] and kq["loi_nhan"] == []
    assert kq["so_lan_nhan"] == 2160


# ---------------------------------------------------------------- nhóm 3
def _dong(ma="L5D-XX-01", sach="TKCM", vi_tri="tr.pdf 100", trang_in="80", khoa="天芮落震巽二宫"):
    return {"ma": ma, "sach": sach, "vi_tri": vi_tri, "trang_in": trang_in, "khoa_tra": khoa}


TRANG_GIA = {"TKCM": {99: "前页", 100: "古云天芮落震巽二宫病神受克", 101: "后页"}, "KNCM": {200: "壬午日 巳时"}}


def test_bang_quy_tac_dat_va_ca_sai():
    assert Q.kiem_bang_quy_tac([_dong()], TRANG_GIA) == []
    # trang N±1
    assert Q.kiem_bang_quy_tac([_dong(vi_tri="tr.pdf 99", trang_in="79")], TRANG_GIA) == []
    # khoảng trang
    assert Q.kiem_bang_quy_tac([_dong(vi_tri="tr.pdf 100–101", trang_in="80–81")], TRANG_GIA) == []
    # KNCM lệch 28; OCR nhầm 王 / 壬, 已 / 巳
    assert Q.kiem_bang_quy_tac([_dong(sach="KNCM", vi_tri="tr.pdf 200", trang_in="172", khoa="王午日已时")], TRANG_GIA) == []
    # ca cố ý sai
    sai = [
        _dong("A", trang_in="72"),                              # trang_in tính sai
        _dong("B", sach="KNCM", trang_in="80"),                 # dùng lệch 20 cho KNCM
        _dong("C", sach="CQ"),                                  # sách ngoài TKCM / KNCM
        _dong("D", khoa=""),                                    # khóa rỗng
        _dong("E", khoa="龙回首寒光闪烁万千"),                    # khóa bịa
        _dong("F", vi_tri="trang 100"),                         # định dạng vị trí sai
        _dong("G", vi_tri="tr.pdf 300", trang_in="280"),        # trang không có chữ
        _dong("H", vi_tri="tr.pdf 105", trang_in="85"),         # khóa có thật nhưng ở trang xa (ngoài N±1)
        _dong("I", vi_tri="tr.pdf 100–101", trang_in="80"),     # khoảng trang mà trang_in thiếu đầu kia
    ]
    ma_loi = {ma for ma, _ in Q.kiem_bang_quy_tac(sai, TRANG_GIA)}
    assert ma_loi == set("ABCDEFGHI")


def test_ty_le_khoa_mo():
    assert Q.ty_le_khoa("天芮落震", "x天芮落震y") == 1.0
    assert Q.ty_le_khoa("壬午日", "王午日") == 1.0          # 王 → 壬
    assert Q.ty_le_khoa("天芮落震巽二宫", "天芮落巽二宫") >= 0.85   # rớt một chữ vẫn ≥ 85 %
    assert Q.ty_le_khoa("天芮落震巽二宫", "完全不同的文字内容") < 0.5
    assert Q.ty_le_khoa("", "abc") == 0.0


def test_bang_that_chi_loi_neu_co_ca_sai():
    """Bảng thật không lỗi (nhanh: chỉ đọc 509 dòng); đổi một khóa thành chữ bịa thì phải trượt đúng dòng đó."""
    dong = Q.doc_bang_l5()
    assert len(dong) > 400
    trang = {s: Q.nap_trang(s) for s in Q.LECH_TRANG}
    assert Q.kiem_bang_quy_tac(dong, trang) == []
    sai = [dict(r) for r in dong]
    sai[10]["khoa_tra"] = "龙回首寒光闪烁万千气象"
    assert [ma for ma, _ in Q.kiem_bang_quy_tac(sai, trang)] == [sai[10]["ma"]]


# ---------------------------------------------------------------- nhóm 4
def test_ma_va_bang_dat_va_ca_sai():
    ma = {"L5D-XX-00": "DB-XX", "L5D-XX-01": "DB-XX", "L5D-XX-02": "DB-XX"}
    dong = [{"ma": m} for m in ma] + [{"ma": "L5D-QU-01"}]
    kq = Q.kiem_ma_va_bang(ma, dong)
    assert kq == {"thieu_dong": [], "dong_thua": [], "trung_dong": []}
    # ca sai: mã trong mã không có dòng
    assert Q.kiem_ma_va_bang({**ma, "L5D-XX-09": "DB-XX"}, dong)["thieu_dong"] == ["L5D-XX-09"]
    # ca sai: dòng bảng của mục không có câu
    assert Q.kiem_ma_va_bang(ma, dong + [{"ma": "L5D-XX-77"}])["dong_thua"] == ["L5D-XX-77"]
    # ca sai: dòng trùng → vừa trùng vừa "không đúng một dòng"
    kq = Q.kiem_ma_va_bang(ma, dong + [{"ma": "L5D-XX-01"}])
    assert kq["trung_dong"] == ["L5D-XX-01"] and kq["thieu_dong"] == ["L5D-XX-01"]


def test_ma_va_bang_that():
    D = Q._dung_than()
    kq = Q.kiem_ma_va_bang(Q.ma_cau_trong_ma(D), Q.doc_bang_l5())
    assert kq == {"thieu_dong": [], "dong_thua": [], "trung_dong": []}
    # ca cố ý sai: bỏ một dòng thật khỏi bảng → phải báo thiếu
    dong = Q.doc_bang_l5()
    ma_bo = Q.ma_cau_trong_ma(D)
    mot = next(iter(ma_bo))
    kq = Q.kiem_ma_va_bang(ma_bo, [r for r in dong if r["ma"] != mot])
    assert kq["thieu_dong"] == [mot]


def test_phan_loai_cau():
    dem = {("M", "A"): [0, 10, 0], ("M", "B"): [10, 0, 0], ("M", "C"): [3, 5, 2], ("M", "D"): [0, 0, 7], ("M", "E"): [0, 0, 0]}
    pl = Q.phan_loai_cau(dem)
    assert [k for k, *_ in pl["khong_bao_gio_ap"]] == [("M", "A"), ("M", "D")]
    assert [k for k, _ in pl["luon_ap"]] == [("M", "B")]
    assert pl["khong_chay"] == [("M", "E")]


def _d_gia(ham):
    cau = SimpleNamespace(ma="L5D-ZZ-01", ngoai_le=(("L5D-ZZ-02", None, "", ""),))
    return SimpleNamespace(MUC_DB=[SimpleNamespace(ma="DB-ZZ", cau=(cau,), xem=())], luan_doan_muc=ham)


def _kq_gia(tt, tt_nl="ap"):
    return SimpleNamespace(cau=(SimpleNamespace(ma="L5D-ZZ-01", trang_thai=tt, ngoai_le=(("L5D-ZZ-02", "", tt_nl, ()),)),))


def test_quet_muc_dat_va_ca_sai():
    kq = Q.quet_muc(1, [0, 1, 2], D=_d_gia(lambda nc, ma: _kq_gia("ap")))
    assert kq["loi"] == [] and kq["trang_thai_la"] == []
    assert kq["dem"][("DB-ZZ", "L5D-ZZ-01")] == [3, 0, 0] and kq["dem"][("DB-ZZ", "L5D-ZZ-02")] == [3, 0, 0]

    def nem(nc, ma):
        raise ValueError("hỏng")
    kq = Q.quet_muc(1, [0, 1], D=_d_gia(nem))          # ca sai: hàm luận đoán ném lỗi
    assert len(kq["loi"]) == 2 and "ValueError" in kq["loi"][0][3]
    kq = Q.quet_muc(1, [0], D=_d_gia(lambda nc, ma: _kq_gia("co_the")))   # ca sai: trạng thái ngoài tập cho phép
    assert len(kq["trang_thai_la"]) == 1
    kq = Q.quet_muc(1, [0], D=_d_gia(lambda nc, ma: _kq_gia("ap", "la")))   # ca sai: trạng thái lạ ở ngoại lệ
    assert kq["trang_thai_la"][0][3] == "L5D-ZZ-02"


@pytest.mark.slow
def test_quet_muc_that_tren_tap_con():
    kq = Q.quet_muc(3, range(0, 1080, 120))
    assert kq["loi"] == [] and kq["trang_thai_la"] == []
    D = Q._dung_than()
    assert kq["so_lan"] == 3 * 9 * len(D.MUC_DB)


# ---------------------------------------------------------------- nhóm 5
def test_chan_phi_ban_dat_va_ca_sai():
    from kmdg.loi import ToHopCam

    def chan(nc, ma):
        raise ToHopCam("C6", "thử")
    ngu = [("a", object()), ("b", object())]
    assert Q.kiem_chan_phi_ban(chan, ["M1", "M2"], ngu) == []
    # ca sai: không ném lỗi
    kq = Q.kiem_chan_phi_ban(lambda nc, ma: None, ["M1"], ngu)
    assert [x[2] for x in kq] == ["không ném lỗi"] * 2
    # ca sai: ném lỗi loại khác (TypeError) không tính là chặn đúng cách
    def sai_loai(nc, ma):
        raise TypeError("x")
    kq = Q.kiem_chan_phi_ban(sai_loai, ["M1"], ngu)
    assert len(kq) == 2 and "TypeError" in kq[0][2]


@pytest.mark.slow
def test_chan_phi_ban_that():
    kq = Q.chay_nhom_5()
    assert kq["so_muc"] > 30 and kq["khong_chan"] == [] and kq["khong_chan_dung"] == []


# ---------------------------------------------------------------- bảng kết quả, mã thoát
def test_bang_ket_qua_va_ma_thoat(tmp_path, monkeypatch):
    kq = {"n12": {"tk": {"ngam": {}, "buc": {}}, "so_ban": 3, "loi_hop_le": [], "loi_nhan": [], "so_lan_nhan": 6},
          "lech_tk": [], "so_dong_l5d": 5, "loi_bang": [], "ma_va_bang": {"thieu_dong": [], "dong_thua": [], "trung_dong": []},
          "so_ma_cau": 5, "so_muc": 1, "muc": {"loi": [], "trang_thai_la": [], "so_lan": 3, "dem": {}},
          "phan_loai": {"khong_bao_gio_ap": [], "luon_ap": [], "khong_chay": []},
          "n5": {"so_muc": 1, "so_ngu_canh": 2, "khong_chan": [], "khong_chan_dung": []}, "giay": 0.1}
    assert all(d for _, _, d in Q.bang_ket_qua(kq))
    kq["loi_bang"] = [("L5D-XX-01", "bịa")]          # ca cố ý sai: bảng có lỗi → bất biến 3 trượt
    hang = Q.bang_ket_qua(kq)
    assert [d for _, _, d in hang].count(False) == 1
    kq["lech_tk"] = [("sao_phuc", 239, 240)]         # thêm số đo lệch → trượt thêm
    assert [d for _, _, d in Q.bang_ket_qua(kq)].count(False) == 2
    Q.viet_bao_cao(kq, tmp_path / "bc.md")
    assert "Không đạt" in (tmp_path / "bc.md").read_text(encoding="utf-8")

    monkeypatch.setattr(Q, "chay_tat_ca", lambda **k: kq)
    assert Q.main(["--bao-cao", "", "--buoc", "36"]) == 1
    kq["loi_bang"], kq["lech_tk"] = [], []
    assert Q.main(["--bao-cao", "", "--buoc", "36"]) == 0
