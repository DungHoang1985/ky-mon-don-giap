# -*- coding: utf-8 -*-
"""Test công cụ chép engine sang web Nhật trạch (kế hoạch ghép web G1.1, 07/12/2026). Chạy trên hai kho git giả trong tmp_path,
không đụng D:\\nhat-trach-dai-quai. Mỗi phép kiểm có ca cố ý sai phải trượt."""
import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

from cong_cu import chep_sang_trach_nhat as C

GIT = ["git", "-c", "user.name=t", "-c", "user.email=t@t", "-c", "core.autocrlf=false"]


def git(d, *lenh):
    r = subprocess.run([*GIT, "-C", str(d), *lenh], capture_output=True, text=True, encoding="utf-8")
    assert r.returncode == 0, f"git {lenh}: {r.stderr}"


def kho(d: Path, tep: dict, nhanh="main") -> Path:
    d.mkdir(parents=True, exist_ok=True)
    git(d, "init", "-b", nhanh)
    for k, b in tep.items():
        (d / k).parent.mkdir(parents=True, exist_ok=True)
        (d / k).write_bytes(b)
    git(d, "add", "-A")
    git(d, "commit", "-m", "goc")
    return d


@pytest.fixture
def hai_kho(tmp_path, monkeypatch):
    monkeypatch.setattr(C, "mau_json", lambda: [{"ten": "gia", "md5": "0"}])  # engine thật chỉ chạy ở test chậm cuối tệp
    nguon = kho(tmp_path / "nguon", {"kmdg/__init__.py": b"", "kmdg/a.py": b"x = 1\r\ny = 2\r\n", "kmdg/goi/b.py": b"z = 3\n",
                                     "kmdg/goi/__init__.py": b"", ".gitignore": b"__pycache__/\n"})
    (nguon / "kmdg" / "__pycache__").mkdir()
    (nguon / "kmdg" / "__pycache__" / "a.cpython-312.pyc").write_bytes(b"\0")
    dich = kho(tmp_path / "dich", {"nhattrach/__init__.py": b"", "kmdg/cu_thua.py": b"old\n", "README.md": b"web\n"})
    return nguon, dich


def test_chep_dung_byte_va_ban_chep(hai_kho):
    nguon, dich = hai_kho
    assert C.chep(dich, goc=nguon) == 0
    for k in ("__init__.py", "a.py", "goi/b.py", "goi/__init__.py"):
        assert (dich / "kmdg" / k).read_bytes() == (nguon / "kmdg" / k).read_bytes()  # giữ nguyên CRLF / LF
    assert not (dich / "kmdg" / "__pycache__").exists()
    assert not (dich / "kmdg" / "cu_thua.py").exists()                 # tệp thừa trong kmdg đích bị xóa
    assert (dich / "README.md").read_bytes() == b"web\n"                # ngoài kmdg không đụng
    bc = json.loads((dich / "kmdg" / C.TEP_BAN_CHEP).read_bytes())
    assert bc["so_tep"] == 4 and bc["tep"]["a.py"] == C.md5_tep(b"x = 1\ny = 2\n")
    assert bc["commit"] == subprocess.run(["git", "-C", str(nguon), "rev-parse", "HEAD"], capture_output=True,
                                          text=True).stdout.strip()
    assert json.loads((dich / "kmdg" / C.TEP_MAU).read_bytes())["mau"] == [{"ten": "gia", "md5": "0"}]
    assert C.kiem(dich, goc=nguon) == 0


def test_thu_khong_ghi_gi(hai_kho):
    nguon, dich = hai_kho
    truoc = {p: p.read_bytes() for p in dich.rglob("*") if p.is_file() and ".git" not in p.parts}
    assert C.chep(dich, thu=True, goc=nguon) == 0
    sau = {p: p.read_bytes() for p in dich.rglob("*") if p.is_file() and ".git" not in p.parts}
    assert truoc == sau


def test_kiem_bat_tep_dich_bi_sua(hai_kho, capsys):
    nguon, dich = hai_kho
    C.chep(dich, goc=nguon)
    p = dich / "kmdg" / "goi" / "b.py"
    p.write_bytes(b"z = 4\n")  # ca cố ý sai: sửa một byte
    assert C.kiem(dich, goc=nguon) == 1
    assert "đích bị sửa so với bản chép: goi/b.py" in capsys.readouterr().out


def test_kiem_bat_ban_chep_bi_sua_tay(hai_kho, capsys):
    nguon, dich = hai_kho
    C.chep(dich, goc=nguon)
    p = dich / "kmdg" / C.TEP_BAN_CHEP
    bc = json.loads(p.read_bytes())
    bc["tep"]["a.py"] = "0" * 32
    p.write_bytes(json.dumps(bc).encode("utf-8"))
    assert C.kiem(dich, goc=nguon) == 1
    assert "md5_tong" in capsys.readouterr().out


def test_kiem_bat_tep_thua_va_nguon_doi(hai_kho, capsys):
    nguon, dich = hai_kho
    C.chep(dich, goc=nguon)
    (dich / "kmdg" / "la.py").write_bytes(b"")
    (nguon / "kmdg" / "a.py").write_bytes(b"x = 9\r\n")
    assert C.kiem(dich, goc=nguon) == 1
    out = capsys.readouterr().out
    assert "thừa ở đích" in out and "nguồn đã đổi sau lần chép (cần chép lại): a.py" in out


def test_chi_doi_xuong_dong_khong_coi_la_lech(hai_kho):
    nguon, dich = hai_kho
    C.chep(dich, goc=nguon)
    p = dich / "kmdg" / "a.py"
    p.write_bytes(p.read_bytes().replace(b"\r\n", b"\n"))  # git máy khác đổi CRLF → LF
    assert C.kiem(dich, goc=nguon) == 0


def test_tu_choi_kho_dich_ban(hai_kho, capsys):
    nguon, dich = hai_kho
    (dich / "README.md").write_bytes(b"dang sua\n")
    assert C.chep(dich, goc=nguon) == 1
    assert "chưa commit" in capsys.readouterr().out
    assert (dich / "kmdg" / "cu_thua.py").exists() and not (dich / "kmdg" / "a.py").exists()


def test_tu_choi_kho_dich_khong_o_main(hai_kho, capsys):
    nguon, dich = hai_kho
    git(dich, "checkout", "-b", "thu")
    assert C.chep(dich, goc=nguon) == 1
    assert "phải ở main" in capsys.readouterr().out


def test_tu_choi_nguon_ban(hai_kho, capsys):
    nguon, dich = hai_kho
    (nguon / "kmdg" / "a.py").write_bytes(b"x = 5\n")
    assert C.chep(dich, goc=nguon) == 1
    assert "kmdg nguồn có thay đổi chưa commit" in capsys.readouterr().out


def test_tu_choi_dich_khong_phai_nhat_trach(tmp_path, hai_kho, capsys):
    nguon, _ = hai_kho
    la = kho(tmp_path / "la", {"x.txt": b"1"})
    assert C.chep(la, goc=nguon) == 1
    assert "không phải kho Nhật trạch" in capsys.readouterr().out


def test_nguon_that_du_tep():
    tep = C.cac_tep_nguon()
    assert "__init__.py" in tep and "xuat_json.py" in tep and "bang_giao_tiet.py" in tep
    assert not any("__pycache__" in k for k in tep)
    assert all(k.endswith(".py") for k in tep)


@pytest.mark.slow
def test_mau_json_on_dinh_qua_hat_bam():
    """md5 mẫu phải như nhau với hạt băm khác nhau (không thì test phía web trượt ngẫu nhiên)."""
    ma = "import json, sys; sys.path.insert(0, sys.argv[1]); from cong_cu import chep_sang_trach_nhat as C; " \
         "print(json.dumps(C.mau_json()))"
    ra = []
    for hat in ("0", "12345"):
        r = subprocess.run([sys.executable, "-c", ma, str(C.GOC)], capture_output=True, timeout=300,
                           env={**os.environ, "PYTHONHASHSEED": hat, "PYTHONIOENCODING": "utf-8"})
        assert r.returncode == 0, r.stderr.decode("utf-8", "replace")[-1500:]
        ra.append(json.loads(r.stdout))
    assert ra[0] == ra[1] and len(ra[0]) == len(C.MAU_JSON) == 20
    assert len({m["md5"] for m in ra[0]}) == 20  # ca cố ý sai: hai mẫu trùng md5 nghĩa là mẫu thừa / đối số không có tác dụng


def test_tu_choi_khi_kmdg_dich_co_junction(hai_kho, tmp_path, capsys):
    """rglob đi xuyên junction: không chặn thì bước xóa tệp thừa xóa cả tệp thật ở ngoài kmdg (phản biện 07/12/2026)."""
    _winapi = pytest.importorskip("_winapi")
    nguon, dich = hai_kho
    ngoai = tmp_path / "ngoai"
    ngoai.mkdir()
    (ngoai / "quy.py").write_bytes(b"giu\n")
    _winapi.CreateJunction(str(ngoai), str(dich / "kmdg" / "lien"))
    assert C.lien_ket_trong(dich / "kmdg") == [dich / "kmdg" / "lien"]
    assert C.chep(dich, goc=nguon) == 1
    assert "junction" in capsys.readouterr().out
    assert (ngoai / "quy.py").read_bytes() == b"giu\n"
    assert C.lien_ket_trong(nguon / "kmdg") == []  # ca đối chứng: thư mục thường không bị coi là liên kết


def test_ten_chi_khac_hoa_thuong(tmp_path, monkeypatch):
    """Đích có "A.py" (cũ), nguồn có "a.py": trên Windows là một tệp; ghi rồi mới xóa thì mất tệp (phản biện 07/12/2026)."""
    monkeypatch.setattr(C, "mau_json", lambda: [])
    nguon = kho(tmp_path / "nguon", {"kmdg/__init__.py": b"", "kmdg/a.py": b"moi\n"})
    dich = kho(tmp_path / "dich", {"nhattrach/__init__.py": b"", "kmdg/A.py": b"cu\n"})
    assert C.chep(dich, goc=nguon) == 0
    assert (dich / "kmdg" / "a.py").read_bytes() == b"moi\n"
    assert C.kiem(dich, goc=nguon) == 0


def _chay_nhu_cmd(script: Path, tmp_path: Path) -> subprocess.CompletedProcess:
    """Chạy công cụ như trên cmd khi đầu ra bị chuyển hướng: bảng mã cp1252, không bật chế độ UTF-8 của Python."""
    env = {k: v for k, v in os.environ.items() if k not in ("PYTHONUTF8", "PYTHONIOENCODING")}
    env.update(PYTHONIOENCODING="cp1252", PYTHONUTF8="0")
    return subprocess.run([sys.executable, str(script), "--kiem", "--dich", str(tmp_path / "khong_co")],
                          capture_output=True, env=env)


def test_in_tieng_viet_tren_cmd_khong_loi_ma_hoa(tmp_path):
    """Việc (a) Vấn đề mở Ghép web (09/12/2026): in "KHÔNG ĐẠT" trên cmd không được đổ UnicodeEncodeError."""
    r = _chay_nhu_cmd(Path(C.__file__), tmp_path)
    loi = r.stderr.decode("utf-8", "replace")
    assert "UnicodeEncodeError" not in loi, loi
    assert r.returncode == 1 and "KHÔNG ĐẠT: thiếu" in r.stdout.decode("utf-8")


def test_in_tieng_viet_ca_co_y_sai_bo_dong_sua(tmp_path):
    """Ca cố ý sai: bản công cụ bỏ lời gọi _in_utf8() phải đổ UnicodeEncodeError — chứng tỏ test trên thật sự giả được cmd."""
    goc = Path(C.__file__).read_text(encoding="utf-8")
    hong = goc.replace("    _in_utf8()\n", "", 1)
    assert hong != goc
    p = tmp_path / "cong_cu" / "chep_hong.py"
    p.parent.mkdir()
    p.write_text(hong, encoding="utf-8", newline="")
    r = _chay_nhu_cmd(p, tmp_path)
    assert "UnicodeEncodeError" in r.stderr.decode("utf-8", "replace")
