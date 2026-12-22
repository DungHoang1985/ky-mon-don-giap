# -*- coding: utf-8 -*-
"""SD-1 (kế hoạch KE_HOACH_LOI_LUAN_SUY_DIEN.md bản 2, mục 2 và 6; SD0_KIEM_KE.md mục 8 bước 1–2): bảng cửa / sao / thần
tốt xấu của từng hệ, đủ hai chiều, mỗi hệ theo sách chủ đạo của nó (không mượn sách hệ khác — CLAUDE.md quy tắc 2).

Nguồn duy nhất cho mã và cho dòng quy tắc `L5-SD-*` (Phi Bàn, CQ), `L5D-SD-*` (Dương Bàn, TKCM), `L5M-SD-*` (Minh Pháp, MP-LD):
cong_cu/lap_bang_quy_tac_l5*.py đọc DONG_SD. Ảnh trang đã xem 10/12/2026 (Claude): CQ tr.pdf 23, 30, 201, 207, 214, 255, 259;
TKCM tr.pdf 105, 106, 135, 136; MP-LD tr.pdf 6.

Mỗi ô của bảng là (xếp loại, chữ sách, trang in): xếp loại 'cat' / 'hung' / 'trung'; Minh Pháp 朱雀 'theo_vuong' (vượng thì
tiểu cát, thất địa thì hung). Yếu tố sách không xếp thì KHÔNG có trong bảng: xep() trả None → câu cần nó không xét được.

Dùng ở SD-1: Phi Bàn mở các câu nhóm C (「吉神 / 凶神」, 「吉星 / 凶星」, 「凶门」, l5_quan_he loại 'than_xep', 'sao_xep',
'hung_mon'). Phần vượng suy (L5-SD-04, L5M-SD-02 vế sau) chỉ ghi dòng quy tắc, SD-2 mới dùng. Dương Bàn: bảng ở đây khớp các tập
đang chạy (l5_duong_ban_dung_than.CAT_TINH, HUNG_TINH, HUNG_MON, CAT_THAN; l5_duong_ban_muc_4b.HUNG_THAN — test khớp), không đổi
đầu ra Dương Bàn.
"""
from dataclasses import dataclass

CAT, HUNG, TRUNG, THEO_VUONG = "cat", "hung", "trung", "theo_vuong"
KHONG_UNG = "khong_ung"   # Minh Pháp: 「无吉凶」 / 「吉凶无应皆不喜」 — không ứng cát hung (khác 「中平」 trung bình của TKCM)

# ---------------------------------------------------------------- Phi Bàn · Kỳ Môn Chỉ Quy (CQ; trang in = tr.pdf − 15)
# L5-SD-01 cửa: tr.in 8 「八门若遇休开生，诸事逢之皆趁情」; tr.in 199 八门主事: 休 「诸事皆吉」, 生 「百事皆吉」, 开 nhiều việc nên làm;
# 伤 「宜渔猎…俱不宜」, 杜 「余俱不宜」, 死 chỉ 「决断、刑狱、吊丧、埋葬」, 惊 「掩捕盗贼…」; tr.in 186 「惊门为凶门」, 「杜则闭塞阻
# 滞」. 景: sách nói hai chiều (tr.in 186 「景门小喜不久长」, tr.in 199 「宜上书、献策、招贤、谒贵…余俱不宜」) → không xếp (sửa sau
# kiểm toán Gemini SD-1 điểm 8). Trung môn (cung 5) sách không xếp.
MON_PB = {"开": (CAT, "八门若遇休开生，诸事逢之皆趁情", 8), "休": (CAT, "八门若遇休开生", 8),
          "生": (CAT, "八门若遇休开生", 8), "伤": (HUNG, "宜渔猎、捕讨、索债、博戏、收敛货财，俱不宜", 199),
          "杜": (HUNG, "宜捕盗、剪凶、决隐狱、填塞沟壑，余俱不宜", 199), "死": (HUNG, "只宜吊死与行刑", 8), "惊": (HUNG, "惊门为凶门", 186)}
# L5-SD-02 sao: tr.in 8 「辅禽心星为上吉，冲任小吉未全亨。大凶蓬芮不堪使，小凶英柱不精明」
SAO_PB = {"辅": (CAT, "上吉", 8), "禽": (CAT, "上吉", 8), "心": (CAT, "上吉", 8), "冲": (CAT, "小吉", 8),
          "任": (CAT, "小吉", 8), "蓬": (HUNG, "大凶", 8), "芮": (HUNG, "大凶", 8), "英": (HUNG, "小凶", 8),
          "柱": (HUNG, "小凶", 8)}
# L5-SD-03 thần (9 thần Phi Bàn, co_so.CUU_THAN; 元 = 玄武): chỉ xếp thần mà CQ gọi thẳng 吉神 / 贵神 / 凶神 hoặc nói tốt / xấu ở
# mọi cung. tr.in 192 (八将推占年命 — phép 8 tướng; thần quyển 6–13 là 9 thần Phi Bàn, CQ không có bảng tốt xấu riêng cho 9 thần,
# nên bảng này TỔNG HỢP từ tr.in 192 và ví dụ quyển 38): 「阳将阴神值符、太阴、六合、九天扶助」, 「最喜是值符贵神」, 「騰蛇白虎加之，
# 必主有疾」, 「太阴吉神，不拘何宫，加之皆吉」, 「六合之宫，百事和谐」, 「玄武各宫俱不宜」 (trừ cung tật ách, tài bạch), 「九地…为毒为凶」,
# 「九地…诸宫俱不喜」 (trừ tài bạch); ví dụ 10 tr.in 240 「又白虎凶神坐地」, 「所幸…又得地九天神到」; ví dụ 14 tr.in 244 「所喜地坐太常
# 吉神」 (hai ví dụ nói thần địa bàn; câu quyển 6–13 lấy thần thiên bàn theo L5-QU-02). Sửa sau kiểm toán Gemini SD-1 điểm 3: 九天 cát
# (「扶助」, 「所幸」), 九地 hung (cùng chuẩn với 玄武). 勾陈, 朱雀 (chỉ có ở dương độn): CQ dùng làm vai chức năng — 勾陈 là người đòi nợ
# (占讨债 tr.in 42), người bắt trộm (占捕盗 tr.in 47); 朱雀 là tin tức, quan coi thi (tr.in 43, 48) — không xếp tốt xấu chung.
THAN_PB = {"符": (CAT, "最喜是值符贵神", 192), "阴": (CAT, "太阴吉神，不拘何宫，加之皆吉", 192),
           "合": (CAT, "六合之宫，百事和谐", 192), "常": (CAT, "所喜地坐太常吉神", 244),
           "白": (HUNG, "又白虎凶神坐地", 240), "蛇": (HUNG, "騰蛇白虎加之，必主有疾", 192),
           "元": (HUNG, "玄武各宫俱不宜", 192),
           "天": (CAT, "阳将阴神值符、太阴、六合、九天扶助", 192), "地": (HUNG, "九地蒙蒙…幽隐暗计，为毒为凶", 192)}

# ---------------------------------------------------------------- Dương Bàn · Thần Kỳ Chi Môn (TKCM; trang in = tr.pdf − 20)
# L5D-SD-01 cửa: tr.in 115 「开、休、生为三吉门，死、惊、伤为三凶门，杜门、景门中平」 (= L5D-QU-11).
MON_DB = {"开": (CAT, "三吉门", 115), "休": (CAT, "三吉门", 115), "生": (CAT, "三吉门", 115),
          "死": (HUNG, "三凶门", 115), "惊": (HUNG, "三凶门", 115), "伤": (HUNG, "三凶门", 115),
          "杜": (TRUNG, "中平", 115), "景": (TRUNG, "中平", 115)}
# L5D-SD-02 sao: tr.in 116 「天心星、天任星、天禽星、天辅星为四吉星，天冲星是次吉之星；天蓬星、天芮星、天柱星为三凶星；天英星中平」
SAO_DB = {"心": (CAT, "四吉星", 116), "任": (CAT, "四吉星", 116), "禽": (CAT, "四吉星", 116), "辅": (CAT, "四吉星", 116),
          "冲": (CAT, "次吉之星", 116), "蓬": (HUNG, "三凶星", 116), "芮": (HUNG, "三凶星", 116),
          "柱": (HUNG, "三凶星", 116), "英": (TRUNG, "中平", 116)}
# L5D-SD-03 thần (8 thần, co_so.BAT_THAN): tr.in 85 值符 「天乙之神…所到之处，百恶消散」; 腾蛇 「虚诈之神」, 白虎 「凶恶刚猛之神」,
# 玄武 「奸谗小盗之神」; tr.in 86 「太阴、六合、九地、九天为四吉神」.
THAN_DB = {"符": (CAT, "所到之处，百恶消散", 85), "阴": (CAT, "四吉神", 86), "合": (CAT, "四吉神", 86),
           "地": (CAT, "四吉神", 86), "天": (CAT, "四吉神", 86), "蛇": (HUNG, "虚诈之神", 85),
           "白": (HUNG, "凶恶刚猛之神", 85), "玄": (HUNG, "奸谗小盗之神", 85)}

# ---------------------------------------------------------------- Minh Pháp · Kỳ Môn Minh Pháp (MP-LD; trang in = tr.pdf)
# Chỉ chính văn ca quyết + nguyên chú (bỏ 【按】). L5M-SD-01 cửa: tr.6 「休生开兮为吉门，伤杜景死惊凶户。惟有中五无吉凶」.
MON_MP = {"休": (CAT, "休生开兮为吉门", 6), "生": (CAT, "休生开兮为吉门", 6), "开": (CAT, "休生开兮为吉门", 6),
          "伤": (HUNG, "伤杜景死惊凶户", 6), "杜": (HUNG, "伤杜景死惊凶户", 6), "景": (HUNG, "伤杜景死惊凶户", 6),
          "死": (HUNG, "伤杜景死惊凶户", 6), "惊": (HUNG, "伤杜景死惊凶户", 6), "中": (KHONG_UNG, "惟有中五无吉凶，逢之仍属没门路", 6)}
# L5M-SD-02 sao: tr.6 「大凶大否蓬芮宫，次凶次否英柱度。辅禽心星上吉方，天冲天任小吉路」
SAO_MP = {"辅": (CAT, "上吉方", 6), "禽": (CAT, "上吉方", 6), "心": (CAT, "上吉方", 6), "冲": (CAT, "小吉路", 6),
          "任": (CAT, "小吉路", 6), "蓬": (HUNG, "大凶大否", 6), "芮": (HUNG, "大凶大否", 6), "英": (HUNG, "次凶次否", 6),
          "柱": (HUNG, "次凶次否", 6)}
# L5M-SD-03 thần (9 thần, V21): tr.6 「值符九天吉且怡，太阴六合九地利。勾陈螣蛇为最凶，白虎玄武乃灾祟。朱雀旺则小吉云，
# 失地之时转凶事。太常五行化气神，吉凶无应皆不喜」.
THAN_MP = {"符": (CAT, "吉且怡", 6), "天": (CAT, "吉且怡", 6), "阴": (CAT, "太阴六合九地利", 6),
           "合": (CAT, "太阴六合九地利", 6), "地": (CAT, "太阴六合九地利", 6), "勾": (HUNG, "为最凶", 6),
           "蛇": (HUNG, "为最凶", 6), "白": (HUNG, "乃灾祟", 6), "元": (HUNG, "乃灾祟", 6),
           "朱": (THEO_VUONG, "朱雀旺则小吉云，失地之时转凶事", 6), "常": (KHONG_UNG, "太常五行化气神，吉凶无应皆不喜", 6)}
# L5M-SD-04 kỳ nghi: tr.6 「六仪除戊为五凶，三奇总言吉而宜」 (戊 sách không xếp).
KY_NGHI_MP = {"乙": (CAT, "三奇总言吉而宜", 6), "丙": (CAT, "三奇总言吉而宜", 6), "丁": (CAT, "三奇总言吉而宜", 6),
              "己": (HUNG, "六仪除戊为五凶", 6), "庚": (HUNG, "六仪除戊为五凶", 6), "辛": (HUNG, "六仪除戊为五凶", 6),
              "壬": (HUNG, "六仪除戊为五凶", 6), "癸": (HUNG, "六仪除戊为五凶", 6)}

BANG = {("PB", "mon"): MON_PB, ("PB", "sao"): SAO_PB, ("PB", "than"): THAN_PB,
        ("DB", "mon"): MON_DB, ("DB", "sao"): SAO_DB, ("DB", "than"): THAN_DB,
        ("MP", "mon"): MON_MP, ("MP", "sao"): SAO_MP, ("MP", "than"): THAN_MP, ("MP", "ky_nghi"): KY_NGHI_MP}
MA_DONG = {("PB", "mon"): "L5-SD-01", ("PB", "sao"): "L5-SD-02", ("PB", "than"): "L5-SD-03",
           ("DB", "mon"): "L5D-SD-01", ("DB", "sao"): "L5D-SD-02", ("DB", "than"): "L5D-SD-03",
           ("MP", "mon"): "L5M-SD-01", ("MP", "sao"): "L5M-SD-02", ("MP", "than"): "L5M-SD-03",
           ("MP", "ky_nghi"): "L5M-SD-04"}


def xep(he: str, loai: str, chu: str) -> str | None:
    """Xếp loại của một yếu tố theo sách chủ đạo của hệ: 'cat' / 'hung' / 'trung' / 'theo_vuong', None = sách không xếp.
    he: 'PB' | 'DB' | 'MP'; loai: 'mon' | 'sao' | 'than' (| 'ky_nghi' với MP); chu: một chữ (môn, sao, thần như trên bàn)."""
    o = BANG[(he, loai)].get(chu)
    return o[0] if o else None


def tap(he: str, loai: str, xep_loai: str) -> frozenset:
    """Tập chữ có xếp loại cho sẵn (vd tap('PB', 'sao', 'cat') = 5 sao cát)."""
    return frozenset(k for k, v in BANG[(he, loai)].items() if v[0] == xep_loai)


# ---------------------------------------------------------------- dòng quy tắc (nguồn cho lap_bang_quy_tac_l5*.py)
@dataclass(frozen=True)
class DongSD:
    ma: str
    he: str            # 'PB' | 'DB' | 'MP'
    ten: str           # chủ đề nhỏ
    noi_dung: str
    trang: int | tuple  # tr.pdf (một trang hoặc (đầu, cuối))
    khoa: str          # khóa tra (chữ OCR liền ở trang)
    nguon_phu: str = ""
    ghi_chu: str = ""


NGAY_ANH_SD = "10/12/2026"
QD_SD1 = "bao-cao/kiem-toan-ai/2026-12-10-sd1-nghia-than-sao-cua/XU-LY.md"


def _ds(b: dict) -> str:
    """'cát: 开 休 生 · hung: …' theo thứ tự bảng."""
    nhom = {}
    for k, (x, _, _) in b.items():
        nhom.setdefault(x, []).append(k)
    ten = {CAT: "cát", HUNG: "hung", TRUNG: "trung bình", THEO_VUONG: "theo vượng suy", KHONG_UNG: "không ứng cát hung"}
    return " · ".join(f"{ten[x]}: {' '.join(v)}" for x, v in nhom.items())


DONG_SD = (
    # Phi Bàn
    DongSD("L5-SD-01", "PB", "Cửa tốt / xấu (CQ)",
           f"Cửa ({_ds(MON_PB)}). Không xếp: 景 (sách nói hai chiều: 「景门小喜不久长」 tr.in 186, 「宜上书、献策、招贤、谒贵」 tr.in 199), "
           "Trung môn (cung 5). Dùng cho 「吉门」 (= L5-QU-06) và 「凶门」 / 「门凶」 của câu "
           "dụng thần (nghĩa chọn ở L5-SD-05).", 23, "八门若遇休开生",
           "CQ tr.pdf 214 [in 199] 「吉门有气益吉」 | CQ tr.pdf 201 [in 186] 「又如惊门为凶门值夏月」",
           "tr.in 8 nói 休开生 「诸事逢之皆趁情」; tr.in 199: 休 「诸事皆吉」, 生 「百事皆吉」, 伤 「…俱不宜」, 杜 「余俱不宜」, 死 惊 chỉ hợp "
           "tang, hình, bắt cướp, rồi gọi chung 「吉门…凶门」; tr.in 186 gọi thẳng 惊门 là 凶门, 「杜则闭塞阻滞」. CQ không có câu kê "
           "「五凶门」: 凶门 = 伤 杜 死 惊 là đọc theo các câu trên (kiểm toán Gemini SD-1 điểm 8, " + QD_SD1 + ")."),
    DongSD("L5-SD-02", "PB", "Sao tốt / xấu (CQ)",
           f"Sao ({_ds(SAO_PB)}); bậc: 辅 禽 心 上吉, 冲 任 小吉, 蓬 芮 大凶, 英 柱 小凶. Dùng cho 「吉星 / 凶星」 của câu dụng thần "
           "(nghĩa chọn ở L5-SD-05).", 23, "辅禽心星为上吉",
           ghi_chu="Bậc theo nguyên văn tr.in 8 (bài 烟波钓叟歌). Phần sao đổi theo khí ở L5-SD-04."),
    DongSD("L5-SD-03", "PB", "Thần tốt / xấu (CQ)",
           f"Thần ({_ds(THAN_PB)}). Không xếp: 勾陈, 朱雀 (CQ dùng làm vai chức năng: người đòi nợ, người bắt trộm, tin tức) → câu cần "
           "thần tốt / xấu ở cung có thần này không xét được; vì hai thần này chỉ có ở dương độn, dương độn có 2 thần hung (腾蛇, 九地), "
           "âm độn 4 (腾蛇, 白虎, 玄武, 九地) — SD-2 phải đo riêng hai độn. Bảng tổng hợp từ tr.in 192 (phép 8 tướng) và ví dụ quyển 38, "
           "CQ không có bảng riêng cho 9 thần. Dùng cho 「吉神 / 凶神」 của câu dụng thần (nghĩa chọn ở L5-SD-05). Phạm vi 翻变 "
           "(阳将 / 阴神) vẫn theo L5-QU-19.", 207, "太阴吉神",
           "CQ tr.pdf 255 [in 240] 「又白虎凶神坐地」 | CQ tr.pdf 259 [in 244] 「所喜地坐太常吉神」",
           "tr.in 192 (八将推占年命): 「最喜是值符贵神」, 「騰蛇白虎加之，必主有疾」, 「太阴吉神，不拘何宫，加之皆吉」, 「六合之宫，"
           "百事和谐，惟妻妾宫忌之」, 「玄武各宫俱不宜」 (trừ tật ách, tài bạch), 「阳将阴神值符、太阴、六合、九天扶助」, 「九地…为毒为凶」; "
           "tr.in 193 「九地…诸宫俱不喜」, 「九天性烈，他宫不宜，惟官禄宫…」 (九天 nói hai chiều; chọn cát theo 「扶助」 và ví dụ tr.in 240 "
           "「所幸…又得地九天神到」). Sửa sau kiểm toán Gemini SD-1 điểm 3–5."),
    DongSD("L5-SD-04", "PB", "Sao, cửa đổi theo khí (CQ) — chỉ ghi, SD-2 dùng",
           "Sao: 「小凶无气变为吉，大凶无气却平平。吉宿更能逢旺相，万举万全功必成。若遇休囚并废没，劝君不必进前程」 (tr.in 8); "
           "「右九星有气而合奇门，吉者益吉，凶者减凶。若无气而不合奇门，则凶者益凶，吉者不吉」 (tr.in 200). Cửa: 「右八门最怕迫制，"
           "吉门有气益吉，无气减吉，凶门有气益凶，无气减凶」 (tr.in 199). Hai câu sao lệch nhau: tr.in 8 sao hung không khí thì bớt hung / hóa "
           "cát, tr.in 200 sao hung 「无气而不合奇门」 thì càng hung (thêm điều kiện 不合奇门) — SD-2 phải chọn và kiểm toán. Chưa dùng ở "
           "SD-1 (câu dụng thần lấy bảng tĩnh L5-SD-01, 02).",
           23, "小凶无气变为吉", "CQ tr.pdf 214 [in 199] 「右八门最怕迫制」",
           "lớp chữ tr.pdf 23 rớt 「囚」 ở 「休囚并废没」 (ảnh có, xem 10/12/2026); ảnh tr.pdf 215 [in 200] xem 10/12/2026."),
    DongSD("L5-SD-05", "PB", "Nghĩa 「吉神 / 凶神」, 「吉星 / 凶星」, 「凶门」 trong câu dụng thần (CQ)",
           "「吉神 / 凶神」 = thần thiên bàn ở cung xếp cát / hung theo L5-SD-03 (không phải 4 hung cách / 2 cát cách của bài ca tr.in 8, "
           "vì câu sách viết 「凶神凶格」 thành cặp — nếu 凶神 là 4 hung cách thì 「凶神凶格」 thu về 「凶格」, 「六庚宫带凶神」 chỉ còn đúng khi "
           "can ám trên địa tạo cách — và 占立窑 tách 「凶神凶格」 (凶) với 「雀投江、蛇夭矫」 (大凶); ví dụ quyển 38 dùng nhãn 吉神 / 凶神 cho "
           "thần (địa bàn); câu quyển 6–13 lấy thần thiên bàn theo L5-QU-02); 「吉星 / 凶星」 = sao "
           "thiên bàn ở cung xếp cát / hung theo L5-SD-02 (không phải thần sát 明堂, 贵人, 青龙… của tr.in 15 — không có trên bàn); "
           "「凶门」 / 「门凶」 = 伤 杜 死 惊 (L5-SD-01; 景 không xếp). Câu khẳng định 「凶神凶格」, 「凶星凶格」, 「吉格吉星」, 「凶门凶格」: "
           "cả hai cùng ở cung (như 「吉门吉格」 L5-QU-06); câu phủ định 「不得吉星吉格」 = không có cả hai (không 吉星 và không 吉格). Mục tự định nghĩa thì theo mục: 占宿店吉凶 gọi 蓬 英 柱 là 恶星, 「余五星俱吉」 (DT-SU-04 lấy 蓬英柱, không lấy 芮).",
           23, "请看四者是凶神",
           "CQ tr.pdf 30 [in 15] 「等吉星」 | CQ tr.pdf 70 [in 55] 「乘雀投江蛇天矫者大区」",
           "Đo máy 1.080 bàn và kiểm toán Gemini: " + QD_SD1 + "."),
    # Dương Bàn
    DongSD("L5D-SD-01", "DB", "Cửa tốt / xấu (TKCM)", f"Cửa ({_ds(MON_DB)}). Như L5D-QU-11, ghi đủ hai chiều.", 135,
           "开、休、生为三吉门",
           ghi_chu="Khớp tập đang chạy: co_so.CAT_MON, l5_duong_ban_dung_than.HUNG_MON (test)."),
    DongSD("L5D-SD-02", "DB", "Sao tốt / xấu (TKCM)", f"Sao ({_ds(SAO_DB)}). Như L5D-QU-12.", 136,
           "天心星、天任星、天禽星、天辅星为四吉星",
           ghi_chu="Khớp tập đang chạy: l5_duong_ban_dung_than.CAT_TINH, HUNG_TINH (test)."),
    DongSD("L5D-SD-03", "DB", "Thần tốt / xấu (TKCM)",
           f"Thần ({_ds(THAN_DB)}). 勾陈, 朱雀 ẩn dưới 白虎, 玄武 (tr.in 85–86), không tách riêng.", 105, "为天乙之神的值符",
           "TKCM tr.pdf 106 [in 86] 「其中太阴、六合、九地、九天为」 | TKCM tr.pdf 140 [in 120] 「为凶煞神」",
           "Đổi nguồn chính sang TKCM (sách chủ đạo); tập đang chạy l5_duong_ban_dung_than.CAT_THAN, l5_duong_ban_muc_4b.HUNG_THAN ghi "
           "KNCM tr.pdf 84–86, cùng giá trị (test khớp)."),
    # Minh Pháp
    DongSD("L5M-SD-01", "MP", "Cửa tốt / xấu (MP-LD)", f"Cửa ({_ds(MON_MP)}); Trung 5 「逢之仍属没门路」 (tránh).", 6,
           "休生开兮为吉门", ghi_chu="Nguyên chú: ba cửa cát là dương khí động, năm cửa hung là âm khí ngưng."),
    DongSD("L5M-SD-02", "MP", "Sao tốt / xấu (MP-LD)",
           f"Sao ({_ds(SAO_MP)}); bậc: 蓬 芮 大凶, 英 柱 次凶, 辅 禽 心 上吉, 冲 任 小吉. Đổi theo đất / khí (chỉ ghi, SD-2 dùng): "
           "「凶逢生处旺更凶，吉至克宫喜转怒。吉得生乡大吉昌，凶归弱地凶不顾。凶星失地变吉神，吉宿非暗凶似蠹」.", 6,
           "辅禽心星上吉方", ghi_chu="Nguyên chú: 天蓬临于坤艮宫受土之克，何凶之有. Bỏ lời 【按】 của người chép."),
    DongSD("L5M-SD-03", "MP", "Thần tốt / xấu (MP-LD)",
           f"Thần ({_ds(THAN_MP)}). 朱雀: vượng thì tiểu cát, thất địa thì hung (SD-2 xét theo vượng suy). 太常: không ứng.", 6,
           "值符九天吉且怡"),
    DongSD("L5M-SD-04", "MP", "Kỳ nghi tốt / xấu (MP-LD)", f"Kỳ nghi ({_ds(KY_NGHI_MP)}); 戊 sách không xếp.", 6,
           "六仪除戊为五凶"),
)
