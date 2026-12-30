# Phó Minh Tuấn - Sản phẩm mẫu QA / BA

Các sản phẩm dưới đây lấy từ công việc QA và BA thực tế. Tên dự án, URL, tài khoản test, địa chỉ server, tên API và dữ liệu thật đã được ẩn hoặc thay bằng giá trị mẫu.

| # | Sản phẩm | Thư mục | Thể hiện kỹ năng |
|---|---|---|---|
| 1 | Prototype và tài liệu phân tích BA: màn theo dõi lệnh đang mở | `04_BA_Prototype_OpenTrades/` | Phân tích yêu cầu, chốt quy tắc dữ liệu, dựng prototype, đặt câu hỏi cho Dev |
| 2 | Tool nạp balance hàng loạt cho tài khoản MT5 test | `02_MT5_Bulk_Deposit_Tool/` | Chuẩn bị dữ liệu test bằng script, MT5 Manager API |
| 3 | Script scan CVE của dependency | `03_CVE_Scan_Script/` | Kiểm tra bảo mật cơ bản bằng nguồn dữ liệu công khai |

## 1. Prototype và tài liệu phân tích BA

Yêu cầu: người dùng xem được các lệnh đang mở của từng EA (Expert Advisor) tại Dashboard và trang lịch sử sử dụng EA.

- `prototype/index.html`: prototype HTML tương tác. Bấm EA Usage History ở menu trái, bấm View Details trên một dòng Running, đổi ô Status giữa All / Running / Completed. Số liệu trên màn là số mẫu.
- `BA_Analysis_OpenTrades.pdf` (bản Word kèm theo): mục tiêu, hiện trạng, 5 quyết định thiết kế, quy tắc tính số liệu, quy tắc kiểm thử rút ra, 5 câu hỏi cho Dev, thay đổi đề xuất phía API.
- `OpenTrades_Prototype_Screens.pdf` và 3 ảnh PNG: ảnh chụp 3 màn Dashboard, lịch sử sử dụng EA, chi tiết session.

## 2. Tool nạp balance hàng loạt (Python)

Nạp balance cho danh sách tài khoản MT5 test qua Manager API, thay cho thao tác tay từng tài khoản.

- `detect`: chỉ đọc, thống kê currency của từng tài khoản và xuất file preview, không nạp tiền.
- `deposit`: nạp theo currency, ghi nhật ký để chạy lại không nạp trùng, đọc balance trước và sau để đối chiếu.
- Cần thư viện `MT5Manager` và quyền manager trên server test. Cấu hình theo `mgr_config.example.json`, danh sách tài khoản theo `accounts.example.csv`.

```
python mt5_bulk_deposit.py detect --config mgr_config.json --accounts accounts.csv
python mt5_bulk_deposit.py deposit --limit 3
```

## 3. Script scan CVE (Python)

Tra lỗ hổng đã công bố cho danh sách `tên@phiên_bản`, kèm điểm EPSS và cờ KEV, xuất bảng Markdown. Chỉ dùng thư viện chuẩn của Python và 3 API công khai (OSV, FIRST, CISA).

```
python osv_cve_check.py packages.example.txt npm > ket_qua.md
```

## Ghi chú

Code của hai script, prototype và bản nháp tài liệu được làm với sự hỗ trợ của công cụ AI (Claude Code); phần phân tích, quyết định, chạy thử và kiểm chứng kết quả do tôi thực hiện.
