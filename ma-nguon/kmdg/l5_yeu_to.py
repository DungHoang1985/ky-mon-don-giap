# -*- coding: utf-8 -*-
"""L5 — định vị yếu tố trên bàn Phi Bàn theo Kỳ Môn Chỉ Quy (CQ), cho phần dụng thần và luận đoán.

Quy tắc: quy-tac/quy_tac_L5.csv, nhóm L5-QU; kế hoạch KE_HOACH_L5_PHI_BAN.md mục 2a (anh Dũng duyệt 05/11/2026).
- QU-01: "落宫" của một can là cung có can đó; câu nói rõ lớp thì chỉ xét lớp đó; câu không nói lớp thì lấy lớp thiên
  (sửa L-2, anh Dũng duyệt PA1 08/11/2026; trước đó xét cả thiên, địa, ám). 「X加Y」 vẫn theo L4-QU-01 (thiên/ám trên địa).
- QU-02: sao, môn, thần lấy cung trên thiên bàn; "地盘X" thì lấy địa bàn.
- QU-08: trụ năm/tháng/ngày/giờ (岁干, 月干, 日干, 时干); 「时支宫」 = cung Trực Sử.
- QU-09: 「天乙」 theo V29; QU-10: 「年命日干」 của người hỏi theo V30; QU-11: 「甲子戊」… = vị trí của nghi.
Mỗi vị trí kèm lớp và đối tượng theo kiểu L3 ("can:庚", "sao:芮", "mon:开", "than:朱", "cung:2") để lấy hành,
vượng suy, nhập mộ từ L3.

Cú pháp yếu tố (chuỗi):
  can:X[@lớp,…]   can X (thiên, địa, ám; mặc định thiên, QU-01) sao:X / sao_dia:X  sao thiên / địa bàn
  mon:X           môn                                          than:X / than_dia:X thần thiên / địa bàn
  值符 / 值符_dia  Trực Phù thiên bàn (cung can giờ) / địa bàn (cung tuần thủ)
  值使 · 时支      cung Trực Sử (时支 theo QU-08)               天乙                theo V29
  tru:年|月|日|时[@lớp]  can của trụ (Giáp đổi theo V13)        nguoi:日干          can ngày sinh người hỏi (V30)
  chi_tru:年|月|日|时  cung mang chi của trụ theo cung cố định của 12 chi (L0-LP-06, co_so.CHI_CUNG), vd 'chi_tru:月' =
                  「月建」 (nguyệt kiến, chi tháng; A2 bước 3–4, Thủy Còi quyết theo quyền anh Dũng giao 18/12/2026)
  cung:N          cung cố định                                  cach:MÃ-L4          cung có cách L4 mã đó
  sao_tai:N / sao_dia_tai:N   sao thiên bàn / địa bàn ở cung N (「天盘星临坤之星」, 「坤宫天芮星」)
  can_tai:N / can_dia_tai:N   thiên can / địa can ở cung N
  cung_tai:N      cung N làm yếu tố (hành cung), vd 'cung_tai:mon:生' = 「生门所落之宫」 (体 của 占求财谋望)
  huong           cung hướng người dùng nhập (「所往之方」, 「来方」, QU-11; L5b quyển 6). N trong sao_tai, sao_dia_tai,
                  can_tai cũng có thể là 'huong'. Người dùng không nhập hướng → ChuaCoNguon (điều kiện không xét được).
                  L5b quyển 8: N cũng có thể là một yếu tố có đúng một cung ('mon:生', '值符'), vd 'sao_dia_tai:值符'
                  = 「值符下临之星」 (天乙 riêng của 占放债), 'can_dia_tai:值符' = 干仪 của sao đó (chú ③ tr.pdf 57).
                  Yếu tố đó không có trên bàn → tuple rỗng. L5b quyển 13: N có thể kèm lớp, vd 'mon_tai:can:癸@thiên' = môn ở
                  cung thiên 癸, 'sao_tai:nguoi:日干@địa' = sao thiên bàn ở cung địa can 日干 (lớp thuộc N, không thuộc X_tai).
  mon_tai:N       môn ở cung N; ky_tai:N  tam kỳ (thiên, ám, địa) ở cung N, không có → rỗng (L5b quyển 11; N như trên,
                  vd 'mon_tai:than:朱' = môn ở cung 朱雀 cho 「门迫」, 'ky_tai:than:朱' cho 「奇墓」)
  than_don:X      thần X theo độn: dương độn thiên bàn, âm độn địa bàn (QU-02, 「阳遁于天盘六合所在之方，阴遁于地盘六合
                  所在之宫」 CQ tr.pdf 62; L5b quyển 10, mục 占走失何方)
  sao_天乙        sao của 天乙 theo V29 (「看何星为天乙」, L5b quyển 7): (a) Trực Sử, (b) thiên can giờ → sao thiên bàn ở
                  cung đó; (c), (d) đã là sao (anh Dũng chốt 06/11/2026: mục 占迁移吉凶 theo V29 chung, mặc định (a)).
  tu_duy:日       cung tứ duy là chỗ trường sinh của hành can ngày (「四维长生」, QU-14; L5b quyển 7): 木 → 乾6,
                  火 → 艮8, 金 → 巽4, 水 → 坤2, 土 → 坤2. Can lấy thẳng can của trụ (甲 là Mộc, không đổi thành nghi).
  duong_tuong:X   cung của tướng X trong 8 tướng 「阳将」 (L5c, quyển 32 「八将会门」; theo V31). X là một chữ trong
                  TUONG_8 = 符蛇阴合白元地天 (元 = 玄武). Tướng không có trên bàn (V31 b: thần đó không in trong sơ đồ)
                  → tuple rỗng.
  duong_tuong_tai:N  tướng ở cung N (N như trong sao_tai:), vd 'duong_tuong_tai:值使' = tướng ở cung Trực Sử
                  (「八将会门，是值使门会八将也」 CQ tr.pdf 194). Cung không có tướng → tuple rỗng.
  am_than_tai:N   tướng 阴神 ở cung N (L5-QU-17, quyển 33 「阴神八将起于使」): 8 tướng khởi từ cung Trực Sử; chỉ định nghĩa với
                  V31 (a), V31 (b) → ChuaCoNguon. Cung 5 không có tướng → tuple rỗng.
"""
from dataclasses import dataclass, field

from .bien_the import BIEN_THE, ThamSo
from .co_so import CHI_CUNG, HANH_CAN, HANH_CUNG, HANH_MON, HANH_SAO, HANH_THAN, SAO, VONG_8
from .l2_phi_ban import BanPhiBan
from .l4_cach_cuc import doi_giap
from .loi import ChuaCoNguon, ToHopCam

LOP_CAN = ("thiên", "ám", "địa")
# QU-01 (sửa L-2, anh Dũng duyệt PA1 08/11/2026): yếu tố can không nói lớp (can:X, tru:…, nguoi:… không có '@') lấy
# lớp thiên. Căn cứ CQ tr.pdf 50 [in 35] chú ③ 「天盘时干加地盘水为坎之类」 (「时干宫」 = cung thiên 时干); tr.pdf 260 [in 245]
# ví dụ 15 「年命日干庚同死门飞入离宫」 (thiên 庚 ở 离). Báo cáo: bao-cao/PHUONG_AN_L2_2026-11-08.md.
LOP_MAC_DINH = ("thiên",)
TEN_TRU = {"年": "năm", "岁": "năm", "月": "tháng", "日": "ngày", "时": "giờ"}
# 四维长生 (QU-14): CQ tr.pdf 54 「如甲乙日看乾宫，此四大长生之根也」 (木 → 乾); tr.pdf 74 占物盗去藏于何方 「乘冲、辅，藏西北」
# (木 → 西北 乾), 「乘英星，藏东北」 (火 → 艮), 「乘柱、心…东南」 (金 → 巽), 「元武乘天蓬…西南」 + chú ① 「水长生坤申」
# (水 → 坤), 「芮、禽、任星…西南」 + chú ② 「土亦长生坤申」 (土 → 坤)
TU_DUY = {"木": 6, "火": 8, "金": 4, "水": 2, "土": 2}
# 8 tướng 「阳将」 (V31, L5c lượt 0, anh Dũng duyệt cách B 08/11/2026). CQ tr.pdf 201 [in 186] 「阳将阴神者，八将也。阳将者，
# 以八将值符加于天上本将六甲旬头而行」; tên 8 tướng theo thứ tự đoạn quyển 32 (tr.pdf 184–194). Vòng 8 cung ngoài theo vị trí
# quẻ (坎 艮 震 巽 离 坤 兑 乾), suy từ ví dụ tr.pdf 194 (阳二局戊寅时: 值符 ở cung 2 → 腾蛇 ở cung 7).
TUONG_8 = "符蛇阴合白元地天"
VONG_8_CUNG = VONG_8


def duong_tuong(ban: BanPhiBan, ts: ThamSo | None = None) -> dict:
    """{cung: (chữ tướng, ghi chú)} của 8 tướng 阳将 theo V31 (cung không có tướng thì không có khóa)."""
    ts = ts or ban.tham_so
    if ts.V31 == "b":
        return {p: (ban[p].thien_than, "V31 (b) thần thiên bàn in trong sơ đồ") for p in range(1, 10)
                if ban[p].thien_than in TUONG_8}
    h = ban.cung_can_gio
    gc = ["V31 (a) 值符 ở cung Trực Phù thiên bàn"]
    if h == 5:
        h = 2
        gc.append("Trực Phù ở cung 5 gửi cung 2 (tôi suy ra)")
    c = 1 if ban.cuc.don == "阳" else -1
    gc.append("dương độn thuận" if c == 1 else "âm độn ngược (tôi suy ra theo 九神 「阴遁逆布」 CQ tr.pdf 19)")
    i = VONG_8_CUNG.index(h)
    return {VONG_8_CUNG[(i + c * j) % 8]: (TUONG_8[j], "; ".join(gc)) for j in range(8)}


def am_than(ban: BanPhiBan, ts: ThamSo | None = None) -> dict:
    """{cung: (chữ tướng, ghi chú)} của 8 tướng 阴神 (L5-QU-17, L5c quyển 33; anh Dũng duyệt 09/11/2026, ô tích). CQ tr.pdf 201
    [in 186] 「阴神者，以八将值符加于天上值使之宫而行…时支为阴，故门上之将为阴神」: xếp như 阳将 V31 (a) (vòng 8 cung, dương
    thuận âm ngược, cung 5 gửi 2) nhưng khởi ở cung Trực Sử. V31 (b) (thần in sơ đồ) không định nghĩa 阴神 → ChuaCoNguon."""
    ts = ts or ban.tham_so
    if ts.V31 != "a":
        raise ChuaCoNguon("阴神 chỉ định nghĩa với V31 (a) (L5-QU-17; anh Dũng duyệt 09/11/2026)")
    h = ban.cuc.cung_truc_su
    gc = ["L5-QU-17 值符 ở cung Trực Sử"]
    if h == 5:  # gửi 2 như 阳将
        h = 2
        gc.append("Trực Sử ở cung 5 gửi cung 2 (như 阳将, tôi suy ra)")
    chieu = 1 if ban.cuc.don == "阳" else -1
    gc.append("dương độn thuận" if chieu == 1 else "âm độn ngược (như 阳将, tôi suy ra)")
    i = VONG_8_CUNG.index(h)
    return {VONG_8_CUNG[(i + chieu * j) % 8]: (TUONG_8[j], "; ".join(gc)) for j in range(8)}


def cung_tu_duy(can: str) -> int:
    """Cung tứ duy trường sinh của hành can (QU-14)."""
    return TU_DUY[HANH_CAN[can]]


@dataclass(frozen=True)
class NguoiHoi:
    """Thông tin người hỏi (V30 a). Can chi năm sinh, ngày sinh."""
    nam_sinh: str | None = None
    ngay_sinh: str | None = None


@dataclass(frozen=True)
class ViTri:
    cung: int
    lop: str          # "thiên", "địa", "ám" (can); "thiên bàn", "địa bàn" (sao, thần); "môn"; "cung"
    doi_tuong: str    # kiểu L3: "can:庚", "sao:芮", "mon:开", "than:朱", "cung:2"
    yeu_to: str       # chuỗi yếu tố đã hỏi
    ghi_chu: str = ""

    @property
    def hanh(self) -> str | None:
        loai, x = self.doi_tuong.split(":")
        if loai == "cung":
            return HANH_CUNG[int(x)]
        return {"sao": HANH_SAO, "mon": HANH_MON, "can": HANH_CAN, "than": HANH_THAN}[loai][x]

    def __str__(self):
        return f"{self.doi_tuong}@{self.cung}({self.lop})"


@dataclass
class NguCanh:
    """Những gì cần để định vị và xét điều kiện trên một bàn: bàn, trụ, người hỏi, tham số, L3, L4."""
    ban: BanPhiBan
    nam: str | None = None
    thang: str | None = None
    ngay: str | None = None
    nguoi: NguoiHoi | None = None
    tham_so: ThamSo | None = None
    l3: object = None
    l4: object = None
    v29: str | None = None          # giá trị V29 đang dùng cho mục (chú gần hoặc tham số)
    su_viec: frozenset = frozenset()  # điều người dùng cho biết về việc (新病, 武官, 贼已入境…)
    huong: int | None = None        # cung hướng (QU-11) người dùng nhập; None = không nhập
    canh_bao: list = field(default_factory=list)

    def __post_init__(self):
        # C6 ngay ở ngữ cảnh (như NguCanhDB phía Dương Bàn): bộ yếu tố, quan hệ của Kỳ Môn Chỉ Quy chỉ nhận bàn Phi Bàn.
        # Lối vào công khai đã chặn trước (l4_cach_cuc.kiem_c6); dòng này chặn mọi hàm đi qua ngữ cảnh khi gọi thẳng
        # (vi_tri, danh_gia, chu_khach, moc_ung_ky…) (audit 13/11/2026, T1). Còn lọt: canh_cach, ck04_cung, ck04b_cung
        # nhận bàn trực tiếp, không qua NguCanh (ghi ở vấn đề mở BAN_GIAO 13/11/2026).
        if not isinstance(self.ban, BanPhiBan):
            raise ToHopCam("C6", f"Yếu tố, dụng thần của Kỳ Môn Chỉ Quy chỉ áp lên bàn Phi Bàn (BanPhiBan), không áp lên "
                                 f"{type(self.ban).__name__}")
        self.tham_so = self.tham_so or self.ban.tham_so
        self.v29 = self.v29 or self.tham_so.V29
        self._cache = {}

    @property
    def gio(self) -> str:
        return self.ban.cuc.gio

    def tru(self, t: str) -> str | None:
        return {"年": self.nam, "岁": self.nam, "月": self.thang, "日": self.ngay, "时": self.gio}[t]

    def bao(self, s: str):
        if s not in self.canh_bao:
            self.canh_bao.append(s)

    def vi_tri(self, yeu_to: str) -> tuple:
        if yeu_to not in self._cache:
            self._cache[yeu_to] = vi_tri(self, yeu_to)
        return self._cache[yeu_to]


def _tach_lop(yeu_to: str):
    if "@" in yeu_to:
        x, lop = yeu_to.split("@")
        return x, tuple(lop.split(","))
    return yeu_to, None


def vi_tri_can(ban: BanPhiBan, can: str, lop=None, ts: ThamSo | None = None, nhan: str = "", ghi_chu="") -> tuple:
    """Cung có can: thiên can, ám can (Giáp đổi theo V13), địa can; lop giới hạn lớp (None = cả ba lớp, dùng cho
    「tam kỳ ở cung」). Yếu tố can không nói lớp đi qua vi_tri() với LOP_MAC_DINH (QU-01)."""
    ts = ts or ban.tham_so
    lop = lop or LOP_CAN
    ra = []
    for p in range(1, 10):
        o = ban[p]
        for l, c in (("thiên", o.thien_can), ("ám", doi_giap(o.am_can, ban.cuc.gio, ts)), ("địa", o.dia_can)):
            if l in lop and c == can:
                ra.append(ViTri(p, l, f"can:{can}", nhan or f"can:{can}", ghi_chu))
    return tuple(ra)


def _cung_sao(ban, sao, dia=False):
    for p in range(1, 10):
        if (ban[p].sao_goc if dia else ban[p].thien_sao) == sao:
            return p
    raise ValueError(sao)


def _thien_at(nc: NguCanh) -> tuple:
    """「天乙」 theo V29 (QU-09)."""
    ban, v = nc.ban, nc.v29
    if v == "a":
        p = ban.cuc.cung_truc_su
        return (ViTri(p, "môn", f"mon:{ban[p].mon}", "天乙", "V29 (a) Trực Sử"),)
    if v == "b":
        can = doi_giap(nc.gio[0], nc.gio, nc.tham_so)
        return tuple(ViTri(x.cung, x.lop, x.doi_tuong, "天乙", "V29 (b) thiên can giờ")
                     for x in vi_tri_can(ban, can, ("thiên",), nc.tham_so))
    h = ban.cung_can_gio
    if v == "c":
        return (ViTri(h, "địa bàn", f"sao:{SAO[h - 1]}", "天乙", "V29 (c) sao dưới Trực Phù"),)
    return (ViTri(h, "thiên bàn", f"sao:{ban.cuc.truc_phu}", "天乙", "V29 (d) Trực Phù"),)


def can_nguoi(nc: NguCanh, loai: str = "日干") -> tuple[str | None, str]:
    """Can SINH 「年命日干」 / 「本命」 / 「病人日干」 của người trong việc (V30, QU-10) → (can, ghi chú). loai: 日干 (ngày sinh) hoặc
    年命 (năm sinh). Vai sách ghi 「日干」 trơn không đi qua đây (tru:日 — can ngày lúc lập bàn).
    V30 (a) (mặc định, anh Dũng chốt 11/12/2026): chưa nhập → ChuaCoNguon mang dấu THIEU_SINH (lời luận coi là thiếu đầu vào), KHÔNG thay
    bằng can ngày lập bàn. V30 (b): can ngày lập bàn (cách cũ, chỉ khi người dùng chọn)."""
    ts = nc.tham_so
    if ts.V30 == "a":
        cc = nc.nguoi and (nc.nguoi.ngay_sinh if loai == "日干" else nc.nguoi.nam_sinh)
        if cc:
            return doi_giap(cc[0], cc, ts), f"V30 (a) {loai} sinh của người trong việc ({cc})"
        raise ChuaCoNguon(f"{THIEU_SINH}: chưa nhập {'ngày sinh' if loai == '日干' else 'năm sinh'} của người trong việc "
                          f"(sách nói can sinh — 「年命日干」 / 「本命」; không thay bằng can ngày lập bàn)")
    if not nc.ngay:
        raise ChuaCoNguon("V30 (b) cần trụ ngày lập bàn")
    return doi_giap(nc.ngay[0], nc.ngay, ts), f"V30 (b) can ngày lập bàn ({nc.ngay})"


THIEU_SINH = "V30 (a) thiếu can sinh"   # dấu trong lý do ChuaCoNguon: loi_luan nhận ra là thiếu đầu vào người dùng nhập được


def vi_tri_nhieu(nc, ds) -> tuple:
    """Vị trí của vai gồm nhiều yếu tố (vd DT-CY 人 = nguoi:年命 + nguoi:日干). Yếu tố báo thiếu can sinh (THIEU_SINH) không dừng ở
    yếu tố đầu: thu đủ rồi báo một ChuaCoNguon nêu mọi thứ còn thiếu (Codex vòng 1 loi-sau-lo23, 19/12/2026 — trước đó chưa nhập gì
    chỉ xin năm sinh, nhập xong mới xin tiếp ngày sinh). Lỗi khác giữ cách cũ: lỗi đầu tiên (khi chưa có thiếu sinh) báo ngay."""
    ra, thieu = [], []
    for y in ds:
        try:
            ra.extend(nc.vi_tri(y))
        except ChuaCoNguon as e:
            if THIEU_SINH not in str(e):
                if not thieu:
                    raise
                break   # như cũ: lỗi đầu (thiếu sinh) đã chặn vai; yếu tố sau không xét
            thieu.append(str(e))
    if thieu:
        raise ChuaCoNguon("; ".join(thieu))
    return tuple(ra)


def cung_huong(nc: NguCanh, n: str) -> int | None:
    """Số cung trong 'sao_tai:N', 'can_tai:N'…: số 1–9, 'huong' (QU-11), hoặc một yếu tố có đúng một cung (L5b quyển
    8: 'mon:生' = cung 生门, '值符' = cung Trực Phù). Yếu tố không có trên bàn (vd 勾陈 ở âm độn) → None."""
    if n.isdigit():
        return int(n)
    if n != "huong":
        cs = {v.cung for v in nc.vi_tri(n)}
        if len(cs) > 1:
            raise ValueError(f"{n} có nhiều cung {sorted(cs)}: không dùng làm cung của 'X_tai:' được")
        return cs.pop() if cs else None
    if nc.huong is None:
        raise ChuaCoNguon("QU-11: người dùng chưa nhập hướng (所往之方 / 来方)")
    if nc.huong not in range(1, 10):
        raise ValueError(f"hướng phải là cung 1–9, không phải {nc.huong}")
    return nc.huong


def vi_tri(nc: NguCanh, yeu_to: str) -> tuple:
    """[(ViTri)] của một yếu tố. Yếu tố không có trên bàn (vd 朱雀 ở âm độn) → tuple rỗng."""
    ban, ts = nc.ban, nc.tham_so
    x, lop = _tach_lop(yeu_to)
    if "_tai:" in yeu_to.split(":", 1)[0] + ":":  # 'X_tai:Y@lớp' (L5b quyển 13): lớp thuộc yếu tố Y, không thuộc X_tai
        x, lop = yeu_to, None
    if x == "huong":
        p = cung_huong(nc, "huong")
        return (ViTri(p, "cung", f"cung:{p}", yeu_to, "QU-11 hướng người dùng nhập"),)
    if x.startswith("tu_duy:"):
        t = x.split(":")[1]
        cc = nc.tru(t)
        if not cc:
            raise ChuaCoNguon(f"{yeu_to}: chưa có trụ {TEN_TRU[t]}")
        p = cung_tu_duy(cc[0])
        return (ViTri(p, "cung", f"cung:{p}", yeu_to,
                      f"QU-14 四维长生: can {TEN_TRU[t]} {cc[0]} ({HANH_CAN[cc[0]]}) → cung {p}"),)
    if x.startswith("can_tai:") or x.startswith("can_dia_tai:"):
        n = x.split(":", 1)[1]
        p = cung_huong(nc, n)
        if p is None:
            return ()
        if x.startswith("can_dia_tai:"):
            return (ViTri(p, "địa", f"can:{ban[p].dia_can}", yeu_to, f"địa can ở cung {p} ({n})"),)
        return (ViTri(p, "thiên", f"can:{ban[p].thien_can}", yeu_to),)
    if x.startswith("mon_tai:"):  # môn ở cung N (L5b quyển 11: 「门迫」 ở cung 朱雀, 「螣蛇所乘天盘门仪」)
        p = cung_huong(nc, x.split(":", 1)[1])
        return () if p is None else (ViTri(p, "môn", f"mon:{ban[p].mon}", yeu_to, f"môn ở cung {p}"),)
    if x.startswith("ky_tai:"):  # tam kỳ (thiên, ám, địa) ở cung N (L5b quyển 11: 「奇墓」 ở cung 朱雀); không có → rỗng
        p = cung_huong(nc, x.split(":", 1)[1])
        if p is None:
            return ()
        return tuple(v for c in "乙丙丁" for v in vi_tri_can(ban, c, None, ts, yeu_to, f"tam kỳ ở cung {p}")
                     if v.cung == p)
    if x.startswith("duong_tuong_tai:"):  # tướng 阳将 ở cung N (V31; L5c 「八将会门」)
        p = cung_huong(nc, x.split(":", 1)[1])
        t = None if p is None else duong_tuong(ban, ts).get(p)
        return () if t is None else (ViTri(p, "dương tướng", f"than:{t[0]}", yeu_to, t[1]),)
    if x.startswith("am_than_tai:"):  # tướng 阴神 ở cung N (L5-QU-17, L5c quyển 33); V31 (b) → ChuaCoNguon
        p = cung_huong(nc, x.split(":", 1)[1])
        t = None if p is None else am_than(ban, ts).get(p)
        return () if t is None else (ViTri(p, "âm thần", f"than:{t[0]}", yeu_to, t[1]),)
    if x.startswith("duong_tuong:"):  # cung của tướng 阳将 X (V31)
        t = x.split(":", 1)[1]
        if t not in TUONG_8:
            raise KeyError(f"{yeu_to}: {t} không thuộc 8 tướng {TUONG_8}")
        return tuple(ViTri(p, "dương tướng", f"than:{t}", yeu_to, gc) for p, (tt, gc) in
                     duong_tuong(ban, ts).items() if tt == t)
    if x.startswith("cung_tai:"):  # cung (theo hành cung) của một yếu tố: 「以生门所落之宫为体」
        n = x.split(":", 1)[1]
        p = cung_huong(nc, n)
        return () if p is None else (ViTri(p, "cung", f"cung:{p}", yeu_to, f"cung của {n}"),)
    if x.startswith("can:"):
        return vi_tri_can(ban, x[4:], lop or LOP_MAC_DINH, ts, yeu_to)
    if x.startswith("sao:") or x.startswith("sao_dia:"):
        dia = x.startswith("sao_dia:")
        s = x.split(":")[1]
        return (ViTri(_cung_sao(ban, s, dia), "địa bàn" if dia else "thiên bàn", f"sao:{s}", yeu_to),)
    if x.startswith("sao_tai:") or x.startswith("sao_dia_tai:"):
        p = cung_huong(nc, x.split(":", 1)[1])
        if p is None:
            return ()
        dia = x.startswith("sao_dia_tai:")
        s = ban[p].sao_goc if dia else ban[p].thien_sao
        return (ViTri(p, "địa bàn" if dia else "thiên bàn", f"sao:{s}", yeu_to),)
    if x.startswith("mon:"):
        return tuple(ViTri(p, "môn", x, yeu_to) for p in range(1, 10) if ban[p].mon == x[4:])
    if x.startswith("than_don:"):  # QU-02: thần theo độn (L5b quyển 10, 占走失何方)
        t = x.split(":")[1]
        dia = ban.cuc.don == "阴"
        return tuple(ViTri(p, "địa bàn" if dia else "thiên bàn", f"than:{t}", yeu_to,
                           f"QU-02 {'âm độn: địa bàn' if dia else 'dương độn: thiên bàn'}") for p in range(1, 10)
                     if (ban[p].dia_than if dia else ban[p].thien_than) == t)
    if x.startswith("than:") or x.startswith("than_dia:"):
        dia = x.startswith("than_dia:")
        t = x.split(":")[1]
        return tuple(ViTri(p, "địa bàn" if dia else "thiên bàn", f"than:{t}", yeu_to) for p in range(1, 10)
                     if (ban[p].dia_than if dia else ban[p].thien_than) == t)
    if x == "值符":
        return (ViTri(ban.cung_can_gio, "thiên bàn", f"sao:{ban.cuc.truc_phu}", yeu_to),)
    if x == "值符_dia":
        return (ViTri(ban.cuc.cung_tuan_thu, "địa bàn", f"sao:{ban.cuc.truc_phu}", yeu_to),)
    if x in ("值使", "时支"):
        p = ban.cuc.cung_truc_su
        return (ViTri(p, "môn", f"mon:{ban[p].mon}", yeu_to, "QU-08 时支宫 = cung Trực Sử" if x == "时支" else ""),)
    if x == "天乙":
        return _thien_at(nc)
    if x == "sao_天乙":  # 「看何星为天乙」 (占迁移吉凶): sao của 天乙 theo V29; (a), (b) → sao thiên bàn ở cung đó
        return tuple(v if v.doi_tuong.startswith("sao:") else
                     ViTri(v.cung, "thiên bàn", f"sao:{ban[v.cung].thien_sao}", yeu_to,
                           f"{v.ghi_chu}; sao thiên bàn ở cung {v.cung}") for v in _thien_at(nc))
    if x.startswith("tru:"):
        t = x[4:]
        cc = nc.tru(t)
        if not cc:
            raise ChuaCoNguon(f"{yeu_to}: chưa có trụ {TEN_TRU[t]}")
        can = doi_giap(cc[0], cc, ts)
        return vi_tri_can(ban, can, lop or LOP_MAC_DINH, ts, yeu_to, f"can {TEN_TRU[t]} {cc}")
    if x.startswith("chi_tru:"):  # cung mang chi của trụ (L0-LP-06): 「月建」 = chi tháng (A2, 18/12/2026)
        t = x[8:]
        cc = nc.tru(t)
        if not cc:
            raise ChuaCoNguon(f"{yeu_to}: chưa có trụ {TEN_TRU[t]}")
        p = CHI_CUNG[cc[1]]
        return (ViTri(p, "cung", f"cung:{p}", yeu_to, f"cung mang chi {TEN_TRU[t]} {cc[1]} (L0-LP-06)"),)
    if x.startswith("nguoi:"):
        can, gc = can_nguoi(nc, x[6:])
        return vi_tri_can(ban, can, lop or LOP_MAC_DINH, ts, yeu_to, gc)
    if x.startswith("cung:"):
        p = int(x[5:])
        return (ViTri(p, "cung", f"cung:{p}", yeu_to),)
    if x.startswith("cach:"):
        ma = x[5:]
        return tuple(ViTri(c.cung, c.lop, f"cung:{c.cung}", yeu_to, f"{c.ten} {c.doi_tuong}")
                     for c in nc.l4.tat_ca() if c.quy_tac == ma and c.cung is not None)
    raise KeyError(f"yếu tố không rõ: {yeu_to}")


def mac_dinh_v29() -> str:
    return BIEN_THE["V29"].mac_dinh
