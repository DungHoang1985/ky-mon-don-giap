# Hệ thống Kỳ Môn Độn Giáp — cách dựng môi trường

Đọc trước: `CLAUDE.md`, `BAN_GIAO.md`. Mã Python ở `ma-nguon/` (gói `kmdg`, test ở `ma-nguon/tests`).
Kế hoạch ở `ke-hoach/`, phiên bàn giao cũ ở `nhat-ky/`.

## Git
- Kho làm việc chỉ dùng **tại máy** (có sách gốc, bản dịch, báo cáo). Repo GitHub công khai `DungHoang1985/ky-mon-don-giap` chỉ nhận
  **bản xuất đã lọc** bằng `ma-nguon/cong_cu/xuat_repo_github.py` (anh Dũng chốt 18/12/2026, đã xin phép tác giả).
- **Giấy phép:** mã nguồn theo MIT (`LICENSE`). Chữ trích sách và các tệp đáp án CSV thuộc quyền tác giả sách, dùng với sự cho phép
  của tác giả, **không** thuộc giấy phép MIT, không sao chép lại ngoài mục đích tra cứu cá nhân — xem `NOTICE.md`.
- `.gitignore` loại `sach-goc/`, PDF trong `ban-dich-pdf/`, mọi `_tam/`, bộ đệm, venv.

## Thư viện
| Tệp | Dùng cho |
|---|---|
| `requirements.txt` | engine `kmdg` lúc chạy (skyfield, numpy, jplephem…) |
| `requirements-test.txt` | engine + pytest + ephem: chạy bộ test |
| `requirements-cong-cu.txt` | thêm công cụ OCR, dựng PDF, gọi API, lập báo cáo |

Phiên bản đều ghim đúng bản đang chạy (13/11/2026).

## Lịch thiên văn de421.bsp
- Để **ngoài** dự án: thư mục trong biến môi trường `KMDG_THIEN_VAN`, mặc định `%LOCALAPPDATA%\ky-mon-don-giap\thien-van\de421.bsp`.
- Thiếu tệp thì tải `de421.bsp` của JPL vào đó; lúc chạy engine không gọi mạng.

## Python 3.12 (đích ghép web Trạch nhật)
Dựng venv trong dự án (thư mục `.venv312`, Git bỏ qua):

```bat
py -V:Astral/CPython3.12.12 -m venv .venv312
.venv312\Scripts\python.exe -m pip install -r requirements-test.txt
```

Chạy test (trong `ma-nguon`, `pytest.ini` khai sẵn):

```bat
cd ma-nguon
set PYTHONIOENCODING=utf-8
set OPENBLAS_NUM_THREADS=1
rem Lớp nhanh, chạy trong lúc làm (khoảng 1–2 phút):
..\.venv312\Scripts\python.exe -m pytest -m "not slow"
rem Bộ đủ, chạy trước khi báo xong:
..\.venv312\Scripts\python.exe -m pytest
```

- Lớp nhanh: khoảng 1 phút (8.501 test, đo 13/11/2026). Bộ đủ: khoảng 9 phút khi vừa sửa `kmdg` (lượt quét 1.080 bàn tính lại), khoảng 3 phút khi `kmdg` không đổi (đọc kết quả
  quét đã lưu ở `ma-nguon/.luu-quet/`, theo mã băm của `kmdg`; xem `cong_cu/quet_1080.py`). `set KMDG_LUU_QUET=0` để luôn tính lại.
- Nhãn `slow`: test dùng lượt quét 1.080 bàn và test chạy từ 1 giây trở lên. Test mới chạy quá 1 giây thì gắn
  `@pytest.mark.slow`.

## Python 3.14 (máy đang dùng hằng ngày)
```bat
py -3.14 -m pip install -r requirements-test.txt
cd ma-nguon
py -3.14 -m pytest
```
