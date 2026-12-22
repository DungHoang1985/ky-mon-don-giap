# -*- coding: utf-8 -*-
"""L5b lượt 0 — chặn C6, C7 mạnh hơn (KE_HOACH_L5_PHI_BAN.md mục 9b; tiêu chí B7, B8; KHUNG mục 5).

Trước lượt 0, mỗi chỗ chặn chỉ có 1 test bắt khi thử làm hỏng (BAN_GIAO, phiên kiểm lại L5a). File này phủ:

C6 (bộ cách cục, dụng thần CQ chỉ áp lên bàn Phi Bàn, hệ luận giải Phi Bàn cổ):
- 5 mục đại diện (MUC_DAI_DIEN) × mọi cấu hình cấm do máy liệt kê × 3 đường vào:
  luan_doan tự tính L3/L4; luan_doan nhận L3/L4 truyền sẵn; luan_doan_tu_thoi_diem.
  Trước Đợt 2 (13/11/2026) là mọi mục trong MUC: 26.334 test, nhưng lệnh chặn chạy trước khi đọc mục nên 1 mục phủ đúng
  số dòng mã như 133 mục (audit V5). Anh Dũng duyệt rút còn 5 mục (audit Q2, 13/11/2026; đổi tiêu chí B7, C10) kèm test
  "chặn trước khi đọc mục": MỌI mục (cả mã mục không có thật) × mọi cấu hình cấm × 3 đường vào × bàn giả → C6 với 0 lần
  đọc MUC, gom trong 6 test (khoảng 13 nghìn lần gọi). Test đó bảo đảm mục mới thêm vào cũng bị chặn, kể cả lỗi bỏ chặn
  chỉ với một số mục (rà soát độc lập Đợt 2: bản đầu chỉ thử 3 mã nên lọt lỗi kiểu này).
  Cấu hình cấm = mọi tổ hợp (cơ chế × hệ luận giải × bộ cách cục) mà to_hop không chặn bằng mã khác (C1–C5),
  trừ tổ hợp hợp lệ (Phi Bàn, Phi Bàn cổ, bộ cách cục Phi Bàn cổ). Phép định cục và tầng không thuộc C6 (đó là
  C1, C3, C5) nên giữ cố định: Tháo Bổ, Thời gia (hệ Âm Bàn dùng phép định cục Âm Bàn để không vướng C3).
- Mọi test chặn chạy với các hàm tính (L3, L4, điều kiện, chủ–khách, ứng kỳ, lập bàn từ thời điểm) bị thay bằng
  hàm báo lỗi nếu bị gọi: cấu hình cấm phải dừng ở C6 trước khi tính gì.
- Bàn giả cùng giao diện nhưng không phải BanPhiBan → C6.
- Lớp chặn của L4/L5 không dựa vào NGOAI_LE_C6 của to_hop: thử mở hết ngoại lệ trong to_hop, mã CQ vẫn chặn (mã
  này chỉ tính được bộ của CQ, không tính thay bộ của phái khác).
- Cấu hình hợp lệ đi qua cả 3 đường vào; NGOAI_LE_C6 rỗng.

C7 (không ghép kết luận hai phái):
- Mọi mục × 3 phái khác × câu phái khác ở đầu / giữa / cuối → C7, qua ghep_ket_luan và ghep_voi_phai_khac.
- Mọi câu của ket_luan_theo_he mang nhãn Phi Bàn cổ; hai kết quả L5 cùng phái ghép được; hien_thi_song_song giữ
  riêng từng phái, không nối thành một chuỗi.
"""
from datetime import datetime, timedelta, timezone
from functools import lru_cache
from itertools import product

import pytest
from l5_chung import TAT_CA_BAN, VD, duyet_1080, huong_cua, nc_vd, tru_cua

import kmdg.l4_cach_cuc as L4
import kmdg.l5_dung_than as DT
import kmdg.phi_ban as PB
import kmdg.to_hop as TH
from kmdg.l2_phi_ban import BanPhiBan, lap_ban
from kmdg.l5_dung_than import MUC, LuanDoan, ghep_voi_phai_khac, luan_doan, luan_doan_tu_thoi_diem
from cong_cu.quet_1080 import nguoi_quet  # noqa: E402  (V30 chu sach: nam + ngay sinh nhu phep quet)
from kmdg.loi import ToHopCam
from kmdg.to_hop import (PHEP_THOI_GIA, CauHinh, CoChe, HeLuanGiai, PhepDinhCuc, TangThoiGian, ghep_ket_luan,
                         hien_thi_song_song, kiem_to_hop)

D = HeLuanGiai
MA_MUC = sorted(MUC)
# Mục có ít nhất 1 câu xét được (dùng cho test C7 cần câu áp). Mục mọi câu đều ChuaHoTro (L5b quyển 6: 占贼来否)
# không bao giờ ra câu L5: test riêng test_c7_muc_toan_chua_ho_tro.
MA_MUC_CO_CAU = [m for m in MA_MUC if any(d[0] != "chua_ho_tro" for c in MUC[m].cau for d in c.dk)]
# 5 mục đại diện cho test chặn C6 (Đợt 2, anh Dũng duyệt Q2 13/11/2026): mục đầu bảng (có ưu tiên L5-QU-15); mục cần hướng
# và chủ V29; mục có vai đổi theo việc; mục quyển 33 (L5c, có kết hợp L5-QU-16); mục mọi câu ChuaHoTro.
MUC_DAI_DIEN = ("DT-BD", "DT-JE", "DT-NB", "DT-VC", "DT-ZF")
DUONG_VAO = ("tu_tinh", "truyen_san", "tu_thoi_diem")
T = datetime(2016, 6, 1, 10, 30, tzinfo=timezone(timedelta(hours=8)))


# ---------- máy liệt kê cấu hình ----------
def _ten(ch: CauHinh) -> str:
    bo = ch.bo_cach_cuc.name if ch.bo_cach_cuc else "theo_he"
    return f"{ch.co_che.name}-{ch.he_luan_giai.name}-bo_{bo}-{'+'.join(p.name for p in ch.phep_dinh_cuc)}"


def _hop_le_c6(ch: CauHinh) -> bool:
    return (ch.co_che == CoChe.PHI_BAN and ch.he_luan_giai == D.PHI_BAN_CO
            and (ch.bo_cach_cuc or ch.he_luan_giai) == D.PHI_BAN_CO)


def _to_hop_chan_ma_khac(ch: CauHinh) -> bool:
    """to_hop chặn bằng mã khác C6 (C1–C5): không phải ca của C6, bỏ."""
    try:
        kiem_to_hop(ch)
    except ToHopCam as e:
        return e.ma != "C6"
    return False


def liet_ke_cam() -> list:
    ra = []
    for co, he, bo in product(CoChe, D, (None, *D)):
        phep = (PhepDinhCuc.AM_BAN,) if he == D.AM_BAN else (PhepDinhCuc.THAO_BO,)
        ch = CauHinh(co, TangThoiGian.THOI, phep, he, bo_cach_cuc=bo)
        if not _hop_le_c6(ch) and not _to_hop_chan_ma_khac(ch):
            ra.append(ch)
    return ra


def liet_ke_hop_le() -> list:
    """Mọi cấu hình Phi Bàn + Phi Bàn cổ mà to_hop cho phép (kể cả phạm vi bản 1), mọi phép định cục Thời gia."""
    ra = []
    for phep, bo in product(sorted(PHEP_THOI_GIA, key=lambda p: p.name), (None, D.PHI_BAN_CO)):
        ch = CauHinh(CoChe.PHI_BAN, TangThoiGian.THOI, (phep,), D.PHI_BAN_CO, bo_cach_cuc=bo)
        TH.kiem_cau_hinh(ch)  # to_hop phải cho phép
        ra.append(ch)
    return ra


CAM = liet_ke_cam()
HOP_LE = liet_ke_hop_le()
ID_CAM = [_ten(c) for c in CAM]


def test_may_liet_ke_du_ba_loai_cau_hinh_cam():
    """Danh sách cấm phủ đủ 3 loại của kế hoạch mục 9b, không lẫn cấu hình hợp lệ, không trùng."""
    assert any(c.co_che == CoChe.CHUYEN_BAN for c in CAM)                                   # cơ chế Chuyển Bàn
    assert any(c.co_che == CoChe.PHI_BAN and c.he_luan_giai != D.PHI_BAN_CO for c in CAM)   # hệ luận giải khác
    assert any(c.co_che == CoChe.PHI_BAN and c.he_luan_giai == D.PHI_BAN_CO for c in CAM)   # chỉ bộ cách cục khác
    for he in D:
        if he != D.PHI_BAN_CO:
            assert any(c.he_luan_giai == he for c in CAM), he
            assert any(c.bo_cach_cuc == he and c.he_luan_giai == D.PHI_BAN_CO for c in CAM), he
    assert not any(_hop_le_c6(c) for c in CAM)
    assert len(set(CAM)) == len(CAM)
    assert {_ten(c) for c in HOP_LE} and all(_hop_le_c6(c) for c in HOP_LE)


def test_ngoai_le_c6_rong():
    """Ngoại lệ C6 chỉ thêm khi sách lõi phái B ghi rõ (KHUNG mục 5): hiện chưa có; dòng nào thêm phải có sách + trang."""
    assert TH.NGOAI_LE_C6 == {}
    for khoa, nguon in TH.NGOAI_LE_C6.items():
        assert "tr." in nguon and "·" in nguon, (khoa, nguon)


# ---------- dụng cụ ----------
class DaTinh(Exception):
    """Hàm tính bị gọi khi lẽ ra đã phải chặn C6."""


def _bao_loi(ten):
    def f(*a, **k):
        raise DaTinh(f"{ten} bị gọi trước khi chặn C6")
    return f


@pytest.fixture
def cam_tinh(monkeypatch):
    """Thay mọi hàm tính của L3, L4, L5 và lập bàn từ thời điểm bằng hàm báo lỗi nếu bị gọi."""
    for mod, ten in [(DT, "trang_thai_l3"), (DT, "cach_cuc"), (DT, "danh_gia"), (DT, "NguCanh"), (DT, "vai_cua"),
                     (DT, "xet_cau"), (DT, "giai_cuu"), (DT, "chu_khach"), (DT, "goi_y_phu_su"), (DT, "moc_ung_ky"),
                     (L4, "trang_thai_l3"), (L4, "_khop"),
                     (PB, "lap_ban_tu_thoi_diem"), (PB, "tu_tru"), (PB, "dinh_cuc"), (PB, "lap_ban"),
                     (PB, "trang_thai"), (PB, "cach_cuc")]:
        monkeypatch.setattr(mod, ten, _bao_loi(f"{mod.__name__}.{ten}"))


class MoHet(dict):
    """NGOAI_LE giả: coi như mọi cặp đều có ngoại lệ (để thử lớp chặn riêng của mã CQ)."""

    def __contains__(self, k):
        return True


@pytest.fixture
def mo_het_ngoai_le(monkeypatch):
    monkeypatch.setattr(TH, "NGOAI_LE_C6", MoHet())


class BanGia:
    """Cùng giao diện BanPhiBan (thuộc tính và ô cung chuyển về bàn thật) nhưng không phải BanPhiBan."""

    def __init__(self, that):
        self._that = that

    def __getattr__(self, k):
        return getattr(self._that, k)

    def __getitem__(self, p):
        return self._that[p]


@pytest.fixture(scope="module")
def san():
    """Bàn vd 2 cùng L3, L4 tính sẵn (tính trước khi thay hàm tính)."""
    v = VD["2"]
    nc = nc_vd(2)
    return nc.ban, nc.l3, nc.l4, (v["nam"], v["thang"], v["ngay"])


def _goi(duong, san, muc, ch, ban=None):
    b, l3, l4, (nam, thang, ngay) = san
    b = b if ban is None else ban
    if duong == "tu_tinh":
        return luan_doan(b, muc, nam, thang, ngay, cau_hinh=ch)
    if duong == "truyen_san":
        return luan_doan(b, muc, nam, thang, ngay, cau_hinh=ch, l3=l3, l4=l4)
    return luan_doan_tu_thoi_diem(T, muc, cau_hinh=ch)[1]


def _chan_c6(duong, san, muc, ch, ban=None):
    with pytest.raises(ToHopCam) as e:
        _goi(duong, san, muc, ch, ban)
    assert e.value.ma == "C6", e.value


# ---------- B7: C6 ----------
def test_muc_dai_dien_con_dung_vai_tro():
    """Mỗi mục đại diện vẫn có đúng đặc điểm đã chọn (MUC đổi thì test báo để chọn lại)."""
    from cong_cu.quet_1080 import can_huong
    assert len(MUC_DAI_DIEN) == 5 and set(MUC_DAI_DIEN) <= set(MA_MUC) and MUC_DAI_DIEN[0] == MA_MUC[0]
    assert MUC["DT-BD"].uu_tien
    assert can_huong(MUC["DT-JE"]) and MUC["DT-JE"].chu_v29
    assert MUC["DT-NB"].vai_theo_viec
    assert MUC["DT-VC"].ket_hop
    assert "DT-ZF" not in MA_MUC_CO_CAU


class DemDoc(dict):
    """MUC giả: cùng nội dung MUC thật, đếm mọi lần đọc (lấy mục, hỏi có mục, duyệt, lấy độ dài)."""

    def __init__(self, that):
        super().__init__(that)
        self.so_lan = 0

    def _dem(self, ten, *a):
        self.so_lan += 1
        return getattr(super(), ten)(*a)

    def __getitem__(self, k):
        return self._dem("__getitem__", k)

    def get(self, *a):
        return self._dem("get", *a)

    def __contains__(self, k):
        return self._dem("__contains__", k)

    def __iter__(self):
        return self._dem("__iter__")

    def __len__(self):
        return self._dem("__len__")

    def keys(self):
        return self._dem("keys")

    def values(self):
        return self._dem("values")

    def items(self):
        return self._dem("items")


@pytest.mark.parametrize("mo_ngoai_le", (False, True), ids=("ngoai_le_that", "mo_het_ngoai_le"))
@pytest.mark.parametrize("duong", DUONG_VAO)
def test_c6_chan_truoc_khi_doc_muc(duong, mo_ngoai_le, san, cam_tinh, monkeypatch):
    """Chặn C6 trước khi đọc bảng mục (0 lần đọc MUC qua DT.MUC), với mọi mục, mã mục không có thật và mọi cấu hình cấm:
    kết quả chặn không phụ thuộc mục, nên các test chặn từng hàm tính chỉ cần 5 mục đại diện (audit V5, anh Dũng duyệt
    Q2 13/11/2026). Giới hạn: chỉ đếm lần đọc qua tên DT.MUC; vì lặp mọi mục nên lỗi rẽ nhánh theo mã mục vẫn bị bắt."""
    dem = DemDoc(MUC)
    monkeypatch.setattr(DT, "MUC", dem)
    if mo_ngoai_le:
        monkeypatch.setattr(TH, "NGOAI_LE_C6", MoHet())
    for muc in (*MA_MUC, "DT-KHONG-CO-MUC-NAY"):   # mọi mục: bắt cả lỗi bỏ chặn chỉ với một số mục (rà soát Đợt 2)
        for ch in CAM:
            _chan_c6(duong, san, muc, ch)
        if duong != "tu_thoi_diem":
            _chan_c6(duong, san, muc, DT.PHI_BAN_U1B, BanGia(san[0]))
    assert dem.so_lan == 0, f"đọc MUC {dem.so_lan} lần trước khi chặn C6"
    # Đối chứng: cấu hình hợp lệ thì có đọc MUC (bộ đếm hoạt động)
    if duong != "tu_thoi_diem":
        monkeypatch.undo()
        monkeypatch.setattr(DT, "MUC", dem)
        _goi(duong, san, MA_MUC[0], HOP_LE[0])
        assert dem.so_lan > 0


@pytest.mark.parametrize("duong", DUONG_VAO)
@pytest.mark.parametrize("ch", CAM, ids=ID_CAM)
@pytest.mark.parametrize("muc", MUC_DAI_DIEN)
def test_c6_moi_muc_moi_cau_hinh_cam_chan_truoc_khi_tinh(muc, ch, duong, san, cam_tinh):
    _chan_c6(duong, san, muc, ch)


@pytest.mark.parametrize("duong", DUONG_VAO)
@pytest.mark.parametrize("ch", CAM, ids=ID_CAM)
@pytest.mark.parametrize("muc", MUC_DAI_DIEN)
def test_c6_khong_dua_vao_ngoai_le_cua_to_hop(muc, ch, duong, san, mo_het_ngoai_le, cam_tinh):
    """Mở hết NGOAI_LE_C6 của to_hop: kiem_c6 của mã CQ vẫn chặn từng loại (cơ chế, hệ luận giải, bộ cách cục)."""
    _chan_c6(duong, san, muc, ch)


@pytest.mark.parametrize("duong", DUONG_VAO[:2])
@pytest.mark.parametrize("muc", MUC_DAI_DIEN)
def test_c6_ban_gia_khong_phai_phi_ban(muc, duong, san, cam_tinh):
    ban_gia = BanGia(san[0])
    assert not isinstance(ban_gia, BanPhiBan) and ban_gia[1] == san[0][1] and ban_gia.cuc == san[0].cuc
    _chan_c6(duong, san, muc, DT.PHI_BAN_U1B, ban_gia)


@pytest.mark.parametrize("ch", CAM, ids=ID_CAM)
def test_c6_cach_cuc_l4_tu_chan(ch, san, cam_tinh):
    """L4 tự chặn khi gọi thẳng (không qua L5), trước khi tính L3 hay xét điều kiện."""
    b, l3, *_ = san
    for tt in (None, l3):
        with pytest.raises(ToHopCam) as e:
            L4.cach_cuc(b, tt, cau_hinh=ch)
        assert e.value.ma == "C6"


@pytest.mark.parametrize("ch", CAM, ids=ID_CAM)
def test_c6_cach_cuc_l4_khong_dua_vao_ngoai_le(ch, san, mo_het_ngoai_le, cam_tinh):
    with pytest.raises(ToHopCam) as e:
        L4.cach_cuc(san[0], san[1], cau_hinh=ch)
    assert e.value.ma == "C6"


def test_c6_cach_cuc_l4_ban_gia(san, cam_tinh):
    with pytest.raises(ToHopCam) as e:
        L4.cach_cuc(BanGia(san[0]), san[1])
    assert e.value.ma == "C6"


@pytest.mark.parametrize("ch", HOP_LE, ids=[_ten(c) for c in HOP_LE])
@pytest.mark.parametrize("muc", MA_MUC)
def test_c6_cau_hinh_hop_le_di_qua(muc, ch, san):
    """Không chặn nhầm: tự tính và truyền sẵn L3/L4 cho cùng kết quả."""
    a = _goi("tu_tinh", san, muc, ch)
    b = _goi("truyen_san", san, muc, ch)
    for kq in (a, b):
        assert isinstance(kq, LuanDoan) and kq.muc == muc and kq.he == D.PHI_BAN_CO
    assert a.ma_ap() == b.ma_ap()
    assert [c.ma for c, _ in a.khong_ap] == [c.ma for c, _ in b.khong_ap]
    assert [c.ma for c, _ in a.chua_xet] == [c.ma for c, _ in b.chua_xet]


@lru_cache(maxsize=None)
def _tu_thoi_diem(ch):
    return PB.lap_ban_tu_thoi_diem(T, cau_hinh=ch)


@pytest.mark.parametrize("ch", [c for c in HOP_LE if c.phep_dinh_cuc == (PhepDinhCuc.THAO_BO,)],
                         ids=lambda c: _ten(c))
@pytest.mark.parametrize("muc", MA_MUC)
def test_c6_hop_le_di_qua_tu_thoi_diem(muc, ch):
    """Đường vào thứ ba với cấu hình hợp lệ (bản 1 Phi Bàn chỉ dùng Tháo Bổ: phi_ban.lap_ban_tu_thoi_diem)."""
    kq, ld = luan_doan_tu_thoi_diem(T, muc, cau_hinh=ch)
    goc = _tu_thoi_diem(ch)
    assert isinstance(ld, LuanDoan) and ld.muc == muc and ld.he == D.PHI_BAN_CO
    assert (kq.ban.cuc, kq.tu_tru.ngay) == (goc.ban.cuc, goc.tu_tru.ngay)


def test_c6_tu_thoi_diem_phep_khac_thao_bo_khong_phai_c6():
    """Trí Nhuận, Mao Sơn hợp lệ với C6 nhưng bản 1 Phi Bàn chỉ lập bàn bằng Tháo Bổ: báo ChuaHoTro (có loại, lời Việt;
    trước 13/11/2026 là ValueError thường — audit T2), không báo C6."""
    from kmdg.loi import ChuaHoTro
    for ch in HOP_LE:
        if ch.phep_dinh_cuc != (PhepDinhCuc.THAO_BO,):
            with pytest.raises(ChuaHoTro, match="Tháo Bổ"):
                luan_doan_tu_thoi_diem(T, "DT-SB", cau_hinh=ch)


# ---------- B8: C7 ----------
PHAI_KHAC = [h for h in D if h != D.PHI_BAN_CO]
VI_TRI = ("dau", "giua", "cuoi")
S = (D.PHI_BAN_CO, "câu Phi Bàn cổ khác")


def test_ba_phai_khac():
    assert {h.name for h in PHAI_KHAC} == {"DUONG_BAN", "MINH_PHAP", "AM_BAN"}


@lru_cache(maxsize=None)
def kq_co_cau(ma: str) -> LuanDoan:
    """Kết quả L5 của mục ma trên một bàn trong 1.080 bàn có ít nhất 1 câu áp được (lấy từ lượt duyệt l5_chung)."""
    mau, _ = duyet_1080()
    for c in MUC[ma].cau:
        for kieu, (i, s, _) in mau.get(c.ma, {}).items():
            if kieu[0] != "ap":
                continue
            nam, thang, ngay, sinh = tru_cua(i)
            kq = luan_doan(lap_ban(*TAT_CA_BAN[i]), ma, nam, thang, ngay, nguoi_quet(sinh, TAT_CA_BAN[i]), su_viec=s,
                           huong=huong_cua(i))
            if kq.ap:
                return kq
    raise AssertionError(f"{ma}: không có bàn nào trong 1.080 bàn có câu áp được")


def _chen(ds: list, f, vi_tri: str) -> list:
    i = {"dau": 0, "giua": len(ds) // 2, "cuoi": len(ds)}[vi_tri]
    return ds[:i] + [f] + ds[i:]


@pytest.mark.slow
@pytest.mark.parametrize("vi_tri", VI_TRI)
@pytest.mark.parametrize("phai", PHAI_KHAC, ids=lambda h: h.name)
@pytest.mark.parametrize("muc", MA_MUC_CO_CAU)
def test_c7_ghep_ket_luan_moi_muc_moi_phai_moi_vi_tri(muc, phai, vi_tri):
    kq = kq_co_cau(muc)
    ds = kq.ket_luan_theo_he() + [S]
    f = (phai, f"kết luận {phai.value}")
    ds2 = _chen(ds, f, vi_tri)
    assert len(ds2) >= 3 and ds2.index(f) == {"dau": 0, "giua": len(ds) // 2, "cuoi": len(ds)}[vi_tri]
    if vi_tri == "giua":
        assert 0 < ds2.index(f) < len(ds2) - 1
    with pytest.raises(ToHopCam) as e:
        ghep_ket_luan(ds2)
    assert e.value.ma == "C7" and phai.value in e.value.ly_do and D.PHI_BAN_CO.value in e.value.ly_do


@pytest.mark.slow
@pytest.mark.parametrize("vi_tri", VI_TRI)
@pytest.mark.parametrize("phai", PHAI_KHAC, ids=lambda h: h.name)
@pytest.mark.parametrize("muc", MA_MUC_CO_CAU)
def test_c7_ghep_voi_phai_khac_moi_muc_moi_phai_moi_vi_tri(muc, phai, vi_tri):
    kq = kq_co_cau(muc)
    khac = _chen([S, S], (phai, f"kết luận {phai.value}"), vi_tri)
    with pytest.raises(ToHopCam) as e:
        ghep_voi_phai_khac(kq, khac)
    assert e.value.ma == "C7"


@pytest.mark.slow
@pytest.mark.parametrize("muc", MA_MUC_CO_CAU)
def test_c7_ket_luan_theo_he_mang_nhan_phi_ban_co(muc):
    kq = kq_co_cau(muc)
    kl = kq.ket_luan_theo_he()
    assert kq.he == D.PHI_BAN_CO and len(kl) == len(kq.ap) >= 1
    for (h, k), c in zip(kl, kq.ap):
        assert h == D.PHI_BAN_CO and k == f"{c.ma}: {c.loi}"


@pytest.mark.slow
@pytest.mark.parametrize("muc", MA_MUC_CO_CAU)
def test_c7_cung_phai_ghep_duoc(muc):
    """Một kết quả L5 với câu Phi Bàn cổ khác; hai kết quả L5 của hai mục (cùng phái) ghép được."""
    kq = kq_co_cau(muc)
    dong = [f"{c.ma}: {c.loi}" for c in kq.ap]
    assert ghep_voi_phai_khac(kq, [S]) == "\n".join(dong + [S[1]])
    sau = kq_co_cau(MA_MUC_CO_CAU[(MA_MUC_CO_CAU.index(muc) + 1) % len(MA_MUC_CO_CAU)])
    gop = ghep_ket_luan(kq.ket_luan_theo_he() + sau.ket_luan_theo_he())
    assert gop.split("\n") == dong + [f"{c.ma}: {c.loi}" for c in sau.ap]


@pytest.mark.slow
@pytest.mark.parametrize("phai", PHAI_KHAC, ids=lambda h: h.name)
@pytest.mark.parametrize("muc", MA_MUC_CO_CAU)
def test_c7_hien_thi_song_song_khong_gop(muc, phai):
    kq = kq_co_cau(muc)
    l5 = kq.ket_luan_theo_he()
    f = [(phai, f"kết luận {phai.value} 1"), (phai, f"kết luận {phai.value} 2")]
    ds = _chen(l5 + [S], f[0], "giua") + [f[1]]
    hs = hien_thi_song_song(ds)
    assert set(hs) == {D.PHI_BAN_CO, phai}
    assert hs[D.PHI_BAN_CO] == [k for _, k in l5] + [S[1]]
    assert hs[phai] == [k for _, k in f]
    goc = {k for _, k in ds}
    for ds_phai in hs.values():
        assert isinstance(ds_phai, list) and all(k in goc for k in ds_phai)  # từng câu giữ nguyên, không nối chuỗi


@pytest.mark.parametrize("phai", PHAI_KHAC, ids=lambda h: h.name)
@pytest.mark.parametrize("muc", sorted(set(MA_MUC) - set(MA_MUC_CO_CAU)))
def test_c7_muc_toan_chua_ho_tro(muc, phai):
    """Mục mọi câu ChuaHoTro: không ra câu L5 nào; ghép với phái khác vẫn bị chặn C7 khi có câu Phi Bàn cổ khác."""
    for i in (0, 500, 1000):
        nam, thang, ngay, sinh = tru_cua(i)
        kq = luan_doan(lap_ban(*TAT_CA_BAN[i]), muc, nam, thang, ngay, nguoi_quet(sinh, TAT_CA_BAN[i]), huong=huong_cua(i))
        assert kq.ap == [] and kq.ket_luan_theo_he() == [] and len(kq.chua_xet) == len(MUC[muc].cau)
        with pytest.raises(ToHopCam) as e:
            ghep_voi_phai_khac(kq, [S, (phai, "khác")])
        assert e.value.ma == "C7"


def test_muc_co_cau_du():
    assert set(MA_MUC) - set(MA_MUC_CO_CAU) == {"DT-ZF"}
