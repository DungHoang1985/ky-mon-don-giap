# -*- coding: utf-8 -*-
"""L4 — cách cục của bàn Phi Bàn theo Kỳ Môn Chỉ Quy (CQ) quyển 3–5.

Quy tắc: quy-tac/quy_tac_L4.csv (mã ghi ở từng bảng); kế hoạch KE_HOACH_L4_PHI_BAN.md (anh Dũng duyệt 05/11/2026).
L4 chỉ gọi tên cách, mỗi cách kèm mã quy tắc, nguồn, lớp can và điều kiện hiệu lực; không cộng cát hung, không luận
chủ–khách (L5). Tên cách giữ chữ của sách.
- Quy ước chung L4-QU-01…07: 'X加Y' = can trên X (thiên can hoặc ám can) ở cung có địa can Y; câu nói rõ lớp thì
  chỉ xét lớp đó; câu không nói lớp thì xét cả thiên, ám, địa can; '临' + thần = thần địa bàn; tên cách theo 「为X」,
  điều kiện viết sau là điều kiện hiệu lực (đủ/thiếu); cát môn là Khai, Hưu, Sinh; can Giáp đổi theo V13; xét cả
  Trung 5.
- Cát cách L4-CC-01…30 (Cửu độn theo V28), hung cách L4-HC-01…25 (HC-19…25 đọc thẳng trạng thái L3), thập can khắc
  ứng L4-KU-01…09, tam kỳ đáo cung L4-KU-10, ba bài ca L4-KU-11…13 (chỉ tra, sách không nói áp vào đâu).
- Chỗ sách chưa đủ chữ (CHUA_HO_TRO) báo ChuaHoTro; ô sách không có (乙到兑, tam kỳ ở Trung 5) báo ChuaCoNguon.
- Chặn C6: chỉ nhận bàn Phi Bàn với hệ luận giải Phi Bàn cổ.
"""
from dataclasses import dataclass

from .bien_the import ThamSo
from .co_so import CAT_MON, HANH_CAN, KHAC, TEN_CUNG
from .l1_cuc import tuan_thu
from .l2_phi_ban import BanPhiBan
from .l3_trang_thai import TrangThaiBan
from .l3_trang_thai import trang_thai as trang_thai_l3
from .loi import ChuaCoNguon, ChuaHoTro, ToHopCam
from .to_hop import PHI_BAN_U1B, CauHinh, CoChe, HeLuanGiai, kiem_to_hop

# Nguồn của từng quy tắc = cột sach, vi_tri, trang_in của quy-tac/quy_tac_L4.csv (test_l4_cach_cuc.py kiểm)
NGUON = {
    **{f"L4-QU-0{i}": n for i, n in zip(range(1, 8), [
        "CQ tr.pdf 41 [in 26]", "CQ tr.pdf 263 [in 248]", "CQ tr.pdf 33 [in 18]", "CQ tr.pdf 249 [in 234]",
        "CQ tr.pdf 33 [in 18]", "CQ tr.pdf 41 [in 26]", "CQ tr.pdf 247 [in 232]"])},
    **dict.fromkeys(["L4-CC-01", "L4-CC-02", "L4-CC-03"], "CQ tr.pdf 31 [in 16]"),
    **dict.fromkeys(["L4-CC-04", "L4-CC-04A", "L4-CC-05", "L4-CC-06", "L4-CC-07", "L4-CC-08"], "CQ tr.pdf 32 [in 17]"),
    **dict.fromkeys(["L4-CC-09", "L4-CC-10", "L4-CC-11", "L4-CC-12"], "CQ tr.pdf 33 [in 18]"),
    **{f"L4-CC-{i}": "CQ tr.pdf 34 [in 19]" for i in range(13, 20)},
    **{f"L4-CC-{i}": "CQ tr.pdf 35 [in 20]" for i in ["20", "21", "21A", "21B", "22", "23", "24", "25", "26"]},
    **{f"L4-CC-{i}": "CQ tr.pdf 36 [in 21]" for i in ["27", "27A", "28", "29", "30"]},
    **{f"L4-HC-0{i}": "CQ tr.pdf 37 [in 22]" for i in range(1, 7)},
    **{f"L4-HC-{i:02d}": "CQ tr.pdf 38 [in 23]" for i in range(7, 14)},
    **{f"L4-HC-{i}": "CQ tr.pdf 39 [in 24]" for i in range(14, 21)},
    **{f"L4-HC-{i}": "CQ tr.pdf 40 [in 25]" for i in range(21, 26)},
    **{f"L4-KU-0{i}": n for i, n in zip(range(1, 10), [
        "CQ tr.pdf 41 [in 26]", "CQ tr.pdf 41 [in 26]", "CQ tr.pdf 41–42 [in 26–27]", "CQ tr.pdf 42 [in 27]",
        "CQ tr.pdf 42 [in 27]", "CQ tr.pdf 42 [in 27]", "CQ tr.pdf 42–43 [in 27–28]", "CQ tr.pdf 43 [in 28]",
        "CQ tr.pdf 43 [in 28]"])},
    "L4-KU-10": "CQ tr.pdf 43–44 [in 28–29]",
    "L4-KU-11": "CQ tr.pdf 44 [in 29]",
    "L4-KU-12": "CQ tr.pdf 44 [in 29]",
    "L4-KU-13": "CQ tr.pdf 45 [in 30]",
}

# Phần sách chưa đủ chữ để lập trình (kế hoạch mục 1): không đoán
CHUA_HO_TRO = {
    "L4-CC-04A": "风遁 câu phụ 「又丙奇与开门临坤宫」: sách không nói đây có phải phong độn",
    "L4-CC-20": "三奇得使 「甲己日丙奇…」: sách không nói kỳ phải ở đâu",
    "L4-CC-21A": "玉女守门 「甲己时在丙…」: sách không nói can đó ở đâu, gặp gì",
    "L4-CC-21B": "玉女守门 「乙卯、乙未、丙午、丁酉…加临玉女」: sách không nói 'gia lâm ngọc nữ' là gì trên bàn",
    "L4-CC-27A": "天地奇仪相合 cặp 甲己: can Giáp luôn ẩn dưới nghi tuần thủ",
    "L4-HC-17": "地罗遮格 「天上六壬加时干六癸」: đọc được nhiều cách",
}
# L4-QU-05: CAT_MON (co_so)


@dataclass(frozen=True)
class CachCuc:
    ten: str            # chữ của sách; ô khắc ứng không tên thì rỗng
    loai: str           # "cat", "hung", "khac_ung", "ung_cung"
    quy_tac: str        # mã L4-…
    cung: int | None    # None = cả bàn
    lop: str            # "thiên/địa", "ám/địa", "thiên", "ám", "địa", "môn/cung", "bàn"
    doi_tuong: str = ""
    hieu_luc: tuple = ()  # ((điều kiện, True = đủ / False = thiếu), …) — L4-QU-04
    ghi_chu: str = ""

    @property
    def nguon(self) -> str:
        return NGUON[self.quy_tac]

    @property
    def du_hieu_luc(self) -> bool:
        return all(ok for _, ok in self.hieu_luc)


# ---- Bảng của sách ----
# Thập can khắc ứng quyển 5 (L4-KU-01…09): can trên → 9 tên theo can dưới 戊乙丙丁己庚辛壬癸 (chữ theo ảnh 05/11)
DUOI = "戊乙丙丁己庚辛壬癸"
KHAC_UNG_TEN = {
    "戊": "伏吟 青龙合灵 青龙返首 青龙耀明 贵人入狱 值符飞宫 青龙折足 龙入天牢 青龙华盖",
    "乙": "利阴害阳 日奇伏吟 奇仪顺生 奇仪相佐 日奇入雾 日奇被刑 青龙逃走 日奇入地 华盖青龙",
    "丙": "飞鸟跌穴 日月并行 月奇孛师 星奇朱雀 火孛入刑 荧入太白 谋事成就 火入天罗 华盖孛师",
    "丁": "青龙转光 人遁 星随月转 奇入太阴 火入勾陈 年月日时格 朱雀入狱 五神互合 朱雀投江",
    "己": "犬遇青龙 墓神不明 火孛地户 朱雀入墓 地户逢鬼 刑格 游魂入墓 地网高张 地刑元武",
    "庚": "太白天乙伏宫 太白蓬星 太白入荧 亭亭之格 刑格 太白同宫 白虎干格 - 大格",
    "辛": "困龙被伤 白虎猖狂 干合孛师 狱神得奇 入狱自刑 白虎出力 伏吟天庭 凶蛇入狱 天牢华盖",
    "壬": "蛇化龙 小蛇 水蛇入火 干合蛇刑 凶蛇入狱 太白擒蛇 螣蛇相缠 蛇入地罗 幼女奸淫",
    "癸": "天乙会合 华盖蓬星 华盖孛师 螣蛇夭矫 华盖地户 太白入网 网盖天牢 复见螣蛇 天网四张",
}
KHAC_UNG = {(tren, d): ("" if t == "-" else t)
            for tren, ds in KHAC_UNG_TEN.items() for d, t in zip(DUOI, ds.split())}
MA_KHAC_UNG = {tren: f"L4-KU-0{i}" for i, tren in enumerate(DUOI, start=1)}

# Tam kỳ đáo cung (L4-KU-10): sách có 23 ô, không có 乙到兑, không có Trung 5
UNG_CUNG = {(k, p) for k in "乙丙丁" for p in (1, 2, 3, 4, 6, 7, 8, 9)} - {("乙", 7)}

# Ba bài ca (L4-KU-11…13), chữ theo ảnh tr.pdf 44–45
CA_THAP_CAN = {"甲": "六甲时行遇贵人", "乙": "三教人逢乙奇神", "丙": "丙逢执器人骑马", "丁": "丁逢眷女礼相迎",
               **dict.fromkeys("戊己", "戊己阴阳人其伴"), **dict.fromkeys("庚辛壬", "庚辛壬逢斗打人"),
               "癸": "六癸山林隐逸士"}
CA_CUU_TINH = {"蓬": "天蓬时逢贵人行，湖海人来有喜欣", "芮": "天芮乡民或匠艺，僧道同行论世情", "冲": "天冲相逢人渔猎",
               "辅": "辅贵阴人三五迎", "禽": "天禽农夫泥土匠", "心": "天心秀士作官人", "柱": "天柱阴人争口舌",
               "任": "天任运土阻行人", "英": "天英火烛文纸赤，聘礼歌欢鼓乐声"}
CA_BAT_MON = {"休": "休遇阴阳贵贱人，江湖游乐捕网宾", "生": "生遇乡谈产业", "伤": "伤逢争讼斗争临",
              "杜": "杜逢逃避男共女，或遇山林乐饮人", "惊": "惊逢骂詈年少妇，赌博贪淫斗闹声", "景": "景遇二人昼饮乐",
              "开": "开逢官贵老年人", "死": "死门病厄并游猎，又遇送柩白衣人"}


def ca_thap_can(can: str) -> tuple[str, str]:
    return CA_THAP_CAN[can], "L4-KU-11"


def ca_cuu_tinh(sao: str) -> tuple[str, str]:
    return CA_CUU_TINH[sao], "L4-KU-12"


def ca_bat_mon(mon: str) -> tuple[str, str]:
    if mon not in CA_BAT_MON:
        raise ChuaCoNguon(f"môn {mon}: 八门克应歌 (CQ tr.pdf 45) chỉ có 8 môn, không có Trung môn")
    return CA_BAT_MON[mon], "L4-KU-13"


def khac_ung(tren: str, duoi: str) -> tuple[str, str]:
    """(tên, mã quy tắc) của ô thập can khắc ứng 'tren加duoi' (tên rỗng: ô sách không đặt tên)."""
    return KHAC_UNG[(tren, duoi)], MA_KHAC_UNG[tren]


def tam_ky_dao_cung(can: str, cung: int) -> str:
    """Tên ô tam kỳ đáo cung (L4-KU-10), ví dụ '乙到乾'. Ô sách không in thì báo ChuaCoNguon."""
    if (can, cung) not in UNG_CUNG:
        raise ChuaCoNguon(f"{can} ở cung {cung}: 三奇到宫应克 (CQ tr.pdf 43–44) không có ô này")
    return f"{can}到{TEN_CUNG[cung]}"


# Điều kiện của cách viết bằng dict: tren/duoi = cặp 'X加Y' (can trên gồm thiên và ám, trừ chi_thien);
# can = một can xét mọi lớp (thiên, ám, địa); mon, cung, than (thần địa bàn, L4-QU-03) = tập giá trị cho phép.
# Hiệu lực: "cat_mon" (Khai Hưu Sinh), "ky_mo_hinh_buc" (惟忌奇墓刑迫), "buc_mo" (忌迫墓).
TEN_HIEU_LUC = {"ky_mo_hinh_buc": "忌奇墓刑迫", "buc_mo": "忌迫墓"}

CUU_DON = {  # V28: (a) lời giải quyển 3, (b) câu ca 九遁歌
    "L4-CC-01": ("天遁", dict(tren="丙", duoi="丁", mon="生"), None),
    "L4-CC-02": ("地遁", dict(tren="乙", duoi="己", mon="开", than="地阴合"), dict(tren="乙", duoi="己", mon="开")),
    "L4-CC-03": ("人遁", dict(tren="丁", duoi="乙", mon="休生", than="阴"), dict(can="丁", mon="休", than="阴")),
    "L4-CC-04": ("风遁", dict(can="乙", mon="开休生", cung={4}), None),
    "L4-CC-05": ("云遁", dict(tren="乙", duoi="辛", mon="开休生", cung={2}), None),
    "L4-CC-06": ("龙遁", dict(tren="乙", duoi="壬", mon="开休生", cung={1}), dict(can="乙", mon="休", cung={1})),
    "L4-CC-07": ("虎遁", dict(tren="乙", duoi="辛", mon="休生", cung={8}), dict(tren="辛", duoi="丙", mon="生", cung={8})),
    "L4-CC-08": ("神遁", dict(can="丙", mon="生", than="天"), None),
    "L4-CC-09": ("鬼遁", dict(tren="辛", duoi="丁", mon="休生杜", cung={8}, than="地"),
                 dict(can="丁", mon="休", than="地")),
}

CACH_DK = [  # (mã, tên, loại, [điều kiện…], hiệu lực, tên điều kiện hiệu lực)
    ("L4-CC-10", "真诈", "cat", [dict(can=k, mon="开休生", than="阴") for k in "乙丙丁"], None, ""),
    ("L4-CC-11", "重诈", "cat", [dict(can=k, mon="开休生", than="地") for k in "乙丙丁"], None, ""),
    ("L4-CC-12", "休诈", "cat", [dict(can=k, mon="开休生", than="合") for k in "乙丙丁"], None, ""),
    ("L4-CC-13", "天假", "cat", [dict(can=k, mon="景", than="天") for k in "乙丙丁"], "buc_mo", ""),
    ("L4-CC-14", "地假", "cat", [dict(can=k, mon="杜", than="地") for k in "丁己癸"], "buc_mo", ""),
    ("L4-CC-15", "人假", "cat", [dict(can="壬", mon="惊", than="天")], "buc_mo", ""),
    ("L4-CC-16", "鬼假", "cat", [dict(can=k, mon="死", than="地") for k in "丁己癸"], "buc_mo", ""),
    ("L4-CC-17", "物假", "cat", [dict(can=k, mon="伤", than="合") for k in "丁己癸"], "buc_mo", ""),
    ("L4-CC-18", "青龙回首", "cat", [dict(tren="戊", duoi="丙")], None, ""),
    ("L4-CC-19", "飞鸟跌穴", "cat", [dict(tren="丙", duoi="戊")], None, ""),
    ("L4-CC-23", "三奇升殿", "cat", [dict(can="乙", cung={3}), dict(can="丙", cung={9}), dict(can="丁", cung={7})],
     None, ""),
    ("L4-CC-24", "奇游禄位", "cat", [dict(can="乙", cung={3}), dict(can="丙", cung={4}), dict(can="丁", cung={9})],
     "cat_mon", "合吉门"),
    ("L4-CC-27", "天地奇仪相合", "cat", [dict(tren=a, duoi=b) for x, y in ("乙庚", "丙辛", "丁壬", "戊癸")
                                       for a, b in ((x, y), (y, x))], "cat_mon", "合得吉门"),
    ("L4-CC-28", "交泰", "cat", [dict(tren="乙", duoi="丁"), dict(tren="丁", duoi="丙")], "cat_mon", "遇吉门"),
    ("L4-CC-29", "天运昌气", "cat", [dict(tren="丁", duoi="乙")], "cat_mon", "遇吉门"),
    ("L4-HC-01", "青龙逃走", "hung", [dict(tren="乙", duoi="辛")], None, ""),
    ("L4-HC-02", "白虎猖狂", "hung", [dict(tren="辛", duoi="乙")], None, ""),
    ("L4-HC-03", "螣蛇妖矫", "hung", [dict(tren="癸", duoi="丁")], None, ""),
    ("L4-HC-04", "朱雀投江", "hung", [dict(tren="丁", duoi="癸")], None, ""),
    ("L4-HC-05", "太白火荧", "hung", [dict(tren="庚", duoi="丙")], None, ""),
    ("L4-HC-06", "荧入太白", "hung", [dict(tren="丙", duoi="庚")], None, ""),
    ("L4-HC-11", "大格", "hung", [dict(tren="庚", duoi="癸", chi_thien=True)], None, ""),
    ("L4-HC-12", "小格", "hung", [dict(tren="庚", duoi="壬", chi_thien=True)], None, ""),
    ("L4-HC-13", "刑格", "hung", [dict(tren="庚", duoi="己")], None, ""),
]


# ---- Đọc bàn ----
def doi_giap(can: str, can_chi_tuan: str, ts: ThamSo) -> str:
    """Can 甲 đổi thành nghi tuần thủ (L4-QU-06, V13): (a) nghi của tuần chứa can_chi_tuan; (b) mọi Giáp lấy 戊."""
    if can != "甲":
        return can
    return tuan_thu(can_chi_tuan)[1] if ts.V13 == "a" else "戊"


def can_tren(ban: BanPhiBan, p: int, ts: ThamSo, chi_thien: bool = False) -> list[tuple[str, str]]:
    """[(lớp, can)] của lớp can trên ở cung p: thiên can, ám can (L4-QU-01)."""
    o = ban[p]
    ra = [("thiên", o.thien_can)]
    if not chi_thien:
        ra.append(("ám", doi_giap(o.am_can, ban.cuc.gio, ts)))
    return ra


def moi_lop(ban: BanPhiBan, p: int, ts: ThamSo) -> list[tuple[str, str]]:
    """[(lớp, can)] của cả ba lớp ở cung p (L4-QU-02)."""
    return can_tren(ban, p, ts) + [("địa", ban[p].dia_can)]


def _khop(ban: BanPhiBan, p: int, dk: dict, ts: ThamSo) -> list[tuple[str, str]]:
    """Các (lớp, đối tượng) ở cung p thỏa điều kiện dk."""
    o = ban[p]
    if "mon" in dk and o.mon not in dk["mon"]:
        return []
    if "cung" in dk and p not in dk["cung"]:
        return []
    if "than" in dk and o.dia_than not in dk["than"]:
        return []
    if "tren" in dk:
        if o.dia_can != dk["duoi"]:
            return []
        return [(f"{lop}/địa", f"{c}加{o.dia_can}") for lop, c in can_tren(ban, p, ts, dk.get("chi_thien", False))
                if c == dk["tren"]]
    return [(lop, c) for lop, c in moi_lop(ban, p, ts) if c == dk["can"]]


def _hieu_luc(loai: str | None, ten_dk: str, ban: BanPhiBan, tt: TrangThaiBan, p: int) -> tuple:
    if loai is None:
        return ()
    if loai == "cat_mon":
        return ((ten_dk, ban[p].mon in CAT_MON),)
    ds = tt[p]
    buc = any(t.ten == "迫" for t in ds)
    if loai == "ky_mo_hinh_buc":  # tam kỳ nhập mộ (L3-NM-01), kích hình (L3-KH-01), môn bức (L3-BC-01)
        xau = buc or any(t.quy_tac in ("L3-NM-01", "L3-KH-01") for t in ds)
    else:  # buc_mo: môn bức; nhập mộ của can tam kỳ, sao, môn (L3-NM-01, L3-NM-03)
        xau = buc or any(t.quy_tac in ("L3-NM-01", "L3-NM-03") for t in ds)
    return ((TEN_HIEU_LUC[loai], not xau),)


@dataclass(frozen=True)
class CachCucBan:
    gio: str
    toan_ban: tuple    # CachCuc của cả bàn
    cung: dict         # cung -> tuple[CachCuc, ...]
    chua_xet: tuple    # ((mã quy tắc, lý do), …): phần sách chưa đủ chữ hoặc không có ô

    def __getitem__(self, cung: int) -> tuple:
        return self.cung[cung]

    def co(self, cung: int | None, ten: str, lop: str | None = None) -> bool:
        ds = self.toan_ban if cung is None else self.cung[cung]
        return any(c.ten == ten and (lop is None or c.lop == lop) for c in ds)

    def tim(self, ten: str) -> list:
        return [c for c in self.tat_ca() if c.ten == ten]

    def tat_ca(self):
        yield from self.toan_ban
        for ds in self.cung.values():
            yield from ds


def kiem_c6_cau_hinh(cau_hinh: CauHinh) -> None:
    """Phần cấu hình của C6: kiểm được trước khi lập bàn (luan_doan_tu_thoi_diem gọi trước khi tính gì).

    Không dựa vào NGOAI_LE_C6 của to_hop: mã L4/L5 ở đây chỉ tính bộ cách cục, dụng thần của CQ, nên dù to_hop có
    ngoại lệ cho phép ghép phái khác, mã này vẫn không tính thay bộ của phái khác được."""
    kiem_to_hop(cau_hinh)
    bo = cau_hinh.bo_cach_cuc or cau_hinh.he_luan_giai
    if cau_hinh.co_che != CoChe.PHI_BAN:
        raise ToHopCam("C6", "Bộ cách cục Kỳ Môn Chỉ Quy viết cho bàn Phi Bàn, không áp lên bàn của cơ chế khác")
    if cau_hinh.he_luan_giai != HeLuanGiai.PHI_BAN_CO or bo != HeLuanGiai.PHI_BAN_CO:
        raise ToHopCam("C6", f"Bộ cách cục Kỳ Môn Chỉ Quy (Phi Bàn cổ) không áp cho hệ luận giải "
                             f"{cau_hinh.he_luan_giai.value} / bộ cách cục {bo.value}")


def kiem_c6(ban, cau_hinh: CauHinh) -> None:
    """C6 (KHUNG mục 5): bộ cách cục CQ chỉ áp lên bàn Phi Bàn, hệ luận giải Phi Bàn cổ."""
    kiem_c6_cau_hinh(cau_hinh)
    if not isinstance(ban, BanPhiBan):
        raise ToHopCam("C6", f"Bộ cách cục Kỳ Môn Chỉ Quy chỉ áp lên bàn Phi Bàn (BanPhiBan), không áp lên "
                             f"{type(ban).__name__}")


def cach_cuc(ban: BanPhiBan, trang_thai: TrangThaiBan | None = None, nam: str | None = None, thang: str | None = None,
             ngay: str | None = None, tham_so: ThamSo | None = None, cau_hinh: CauHinh = PHI_BAN_U1B) -> CachCucBan:
    """Cách cục L4 của bàn. nam, thang, ngay: can chi các trụ (không có thì bỏ các cách cần trụ đó)."""
    kiem_c6(ban, cau_hinh)
    ts = tham_so or ban.tham_so
    tt = trang_thai or trang_thai_l3(ban, ngay, thang, ts)
    gio = ban.cuc.gio
    if tt.gio != gio:
        raise ValueError(f"trạng thái L3 của giờ {tt.gio}, bàn của giờ {gio}")
    cung = {p: [] for p in range(1, 10)}
    toan, chua = [], [(ma, ly_do) for ma, ly_do in CHUA_HO_TRO.items()]
    s, h = ban.cuc.cung_tuan_thu, ban.cung_can_gio

    def them(p, ma, ten, loai, lop, dt="", hl=(), gc=""):
        (toan if p is None else cung[p]).append(CachCuc(ten, loai, ma, p, lop, dt, hl, gc))

    def theo_dk(ma, ten, loai, dks, hl=None, ten_hl="", gc=""):
        for p in range(1, 10):
            for dk in dks:
                for lop, dt in _khop(ban, p, dk, ts):
                    them(p, ma, ten, loai, lop, dt, _hieu_luc(hl, ten_hl, ban, tt, p), gc)

    # Cửu độn (V28)
    for ma, (ten, a, b) in CUU_DON.items():
        dk = b if ts.V28 == "b" and b is not None else a
        theo_dk(ma, ten, "cat", [dk], "ky_mo_hinh_buc", gc=f"V28 ({ts.V28})")
    for ma, ten, loai, dks, hl, ten_hl in CACH_DK:
        theo_dk(ma, ten, loai, dks, hl, ten_hl)

    # Cách theo Trực Phù, cung tuần thủ
    o_h, o_s = ban[h], ban[s]
    if o_h.dia_can in "乙丙丁":
        them(h, "L4-CC-26", "相佐", "cat", "thiên/địa", f"值符加{o_h.dia_can}")
    if o_s.thien_can in "乙丙丁":
        them(s, "L4-CC-25", "欢怡", "cat", "thiên", o_s.thien_can)
    if o_h.dia_can == "庚":
        them(h, "L4-HC-07", "飞宫格", "hung", "thiên/địa", "值符加庚")
    if o_s.thien_can == "庚":
        them(s, "L4-HC-08", "伏宫格", "hung", "thiên/địa", "庚加值符")
    if o_h.dia_can == "癸":
        q = next(p for p in range(1, 10) if ban[p].thien_can == "癸")
        them(h, "L4-HC-16", "天网四张格", "hung", "thiên/địa", "值符加癸",
             gc=f"{'网高' if q >= 5 else '网低'}: thiên 癸 ở cung {q}")

    # Cách theo can các trụ (L4-QU-06)
    tru = {ten: doi_giap(cc[0], cc, ts) for ten, cc in (("năm", nam), ("tháng", thang), ("ngày", ngay), ("giờ", gio))
           if cc}
    if ngay:
        nc = tru["ngày"]
        theo_dk("L4-HC-09", "飞干格", "hung", [dict(tren=nc, duoi="庚")], gc=f"can ngày {nc}")
        theo_dk("L4-HC-10", "伏干格", "hung", [dict(tren="庚", duoi=nc)], gc=f"can ngày {nc}")
        if KHAC[HANH_CAN[gio[0]]] == HANH_CAN[ngay[0]]:
            them(None, "L4-HC-18", "五不遇时", "hung", "bàn", f"{gio[0]}克{ngay[0]}",
                 gc="ngũ hành của can thật; không xét âm dương")
        gio_phu = {"甲己": "己巳", "乙庚": "甲申", "丙辛": "甲午", "丁壬": "甲辰", "戊癸": "甲寅"}
        if any(ngay[0] in k and gio == g for k, g in gio_phu.items()):
            them(None, "L4-CC-22", "天辅时", "cat", "bàn", f"ngày {ngay} giờ {gio}")
    for ma, ten, tren in (("L4-HC-14", "悖格", "丙"), ("L4-HC-15", "年月日时格", "庚")):
        for p in range(1, 10):
            ten_tru = [t for t, c in tru.items() if c == ban[p].dia_can]
            if ten_tru:
                for lop, c in can_tren(ban, p, ts):
                    if c == tren:
                        them(p, ma, ten, "hung", f"{lop}/địa", f"{c}加{ban[p].dia_can}", gc="can " + ", ".join(ten_tru))
    if gio in ("庚午", "庚子", "己卯", "戊子"):
        them(None, "L4-CC-21", "玉女守门", "cat", "bàn", gio)

    # Môn cung hòa nghĩa (từ L3-BC-02)
    for p in range(1, 10):
        for t in tt[p]:
            if t.quy_tac == "L3-BC-02" and t.ten in ("宫生门", "门生宫"):
                them(p, "L4-CC-30", "门宫和义", "cat", "môn/cung", "和" if t.ten == "宫生门" else "义",
                     ((("遇吉门", ban[p].mon in CAT_MON),)), f"{t.doi_tuong} {t.ten}; {t.ghi_chu}".rstrip("; "))

    # Hung cách lấy thẳng từ L3 (L4-HC-19…25)
    tu_l3 = {"L3-KH-01": ("L4-HC-19", "六仪击刑"), "L3-NM-01": ("L4-HC-20", "三奇入墓"),
             "L3-NM-03": ("L4-HC-22", "星门入墓"), "L3-BC-01": ("L4-HC-25", "门宫迫制")}
    for p in range(1, 10):
        for t in tt[p]:
            if t.quy_tac in tu_l3:
                ma, ten = tu_l3[t.quy_tac]
                dt = t.ten if ma == "L4-HC-25" else t.doi_tuong
                lop = "môn/cung" if ma == "L4-HC-25" else {"can": "thiên", "mon": "môn", "sao": "sao"}[t.doi_tuong.split(":")[0]]
                them(p, ma, ten, "hung", lop, dt, gc=f"từ {t.quy_tac} {t.doi_tuong} {t.ghi_chu}".rstrip())
    for t in tt.toan_ban:
        if t.quy_tac == "L3-NM-02":
            them(None, "L4-HC-21", "时干入墓", "hung", "bàn", gio, gc="từ L3-NM-02")
        elif t.doi_tuong == "ban" and t.ten in ("伏吟", "返吟"):
            them(None, "L4-HC-23" if t.ten == "伏吟" else "L4-HC-24", t.ten, "hung", "bàn", gc=f"từ {t.quy_tac}")

    # Thập can khắc ứng, tam kỳ đáo cung (quyển 5)
    for p in range(1, 10):
        d = ban[p].dia_can
        for lop, c in can_tren(ban, p, ts):
            ten, ma = khac_ung(c, d)
            them(p, ma, ten, "khac_ung", f"{lop}/địa", f"{c}加{d}", gc="" if ten else "sách không đặt tên ô này")
        for lop, c in moi_lop(ban, p, ts):
            if c in "乙丙丁":
                try:
                    them(p, "L4-KU-10", tam_ky_dao_cung(c, p), "ung_cung", lop, c)
                except ChuaCoNguon as e:
                    chua.append(("L4-KU-10", f"{lop} {e}"))
    return CachCucBan(gio, tuple(toan), {p: tuple(v) for p, v in cung.items()}, tuple(chua))


def xet_cach(ma: str, ban: BanPhiBan, **kw) -> list:
    """Các cách của một mã quy tắc trên bàn; mã chưa đủ chữ thì báo ChuaHoTro (không đoán)."""
    if ma in CHUA_HO_TRO:
        raise ChuaHoTro(f"{ma} ({NGUON[ma]}): {CHUA_HO_TRO[ma]}")
    if ma not in NGUON:
        raise KeyError(ma)
    return [c for c in cach_cuc(ban, **kw).tat_ca() if c.quy_tac == ma]
