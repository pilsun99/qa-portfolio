# Phó Minh Tuấn - Sản phẩm mẫu QA / BA

QA Engineer / Tester, tiếng Nhật JLPT N2. Các sản phẩm dưới đây lấy từ công việc QA và BA thực tế. Tên dự án, URL, tài khoản test, địa chỉ server, tên API và dữ liệu thật đã được ẩn hoặc thay bằng giá trị mẫu.

| # | Sản phẩm | Xem nhanh | Thể hiện kỹ năng |
|---|---|---|---|
| 1 | Prototype và tài liệu phân tích BA: màn theo dõi lệnh đang mở | [Tài liệu BA (PDF)](04_BA_Prototype_OpenTrades/BA_Analysis_OpenTrades.pdf) · [3 màn prototype (PDF)](04_BA_Prototype_OpenTrades/OpenTrades_Prototype_Screens.pdf) | Phân tích yêu cầu, chốt quy tắc dữ liệu, dựng prototype, đặt câu hỏi cho Dev |
| 2 | Tool nạp balance hàng loạt cho tài khoản MT5 test | [mt5_bulk_deposit.py](02_MT5_Bulk_Deposit_Tool/mt5_bulk_deposit.py) | Chuẩn bị dữ liệu test bằng script, MT5 Manager API |
| 3 | Script scan CVE của dependency | [osv_cve_check.py](03_CVE_Scan_Script/osv_cve_check.py) | Kiểm tra bảo mật cơ bản bằng nguồn dữ liệu công khai |

## 1. Prototype và tài liệu phân tích BA

Yêu cầu: người dùng xem được các lệnh đang mở của từng EA (Expert Advisor) tại Dashboard và trang lịch sử sử dụng EA. Prototype dùng để chốt giao diện và quy tắc dữ liệu với PO và Dev trước khi code.

- [BA_Analysis_OpenTrades.pdf](04_BA_Prototype_OpenTrades/BA_Analysis_OpenTrades.pdf): mục tiêu, hiện trạng, 5 quyết định thiết kế, quy tắc tính số liệu, quy tắc kiểm thử rút ra, 5 câu hỏi cho Dev, thay đổi đề xuất phía API.
- [prototype/index.html](04_BA_Prototype_OpenTrades/prototype/index.html): mã nguồn prototype HTML tương tác. Số liệu trên màn là số mẫu.

Màn Dashboard: mỗi thẻ EA có nút View Details.

![Dashboard](04_BA_Prototype_OpenTrades/01_dashboard.png)

Màn lịch sử sử dụng EA: bảng chung cho session Running và Completed, có bộ lọc Status.

![EA Usage History](04_BA_Prototype_OpenTrades/02_ea_usage_history.png)

Màn chi tiết session: bảng lệnh đang mở với cột Position, Current price, SL, TP.

![Chi tiết session](04_BA_Prototype_OpenTrades/03_session_detail.png)

## 2. Tool nạp balance hàng loạt (Python)

[mt5_bulk_deposit.py](02_MT5_Bulk_Deposit_Tool/mt5_bulk_deposit.py) nạp balance cho danh sách tài khoản MT5 test qua Manager API, thay cho thao tác tay từng tài khoản.

- `detect`: chỉ đọc, thống kê currency của từng tài khoản và xuất file preview, không nạp tiền.
- `deposit`: nạp theo currency, ghi nhật ký để chạy lại không nạp trùng, đọc balance trước và sau để đối chiếu.
- Cần thư viện `MT5Manager` và quyền manager trên server test. Cấu hình theo `mgr_config.example.json`, danh sách tài khoản theo `accounts.example.csv`.

```
python mt5_bulk_deposit.py detect --config mgr_config.json --accounts accounts.csv
python mt5_bulk_deposit.py deposit --limit 3
```

## 3. Script scan CVE (Python)

[osv_cve_check.py](03_CVE_Scan_Script/osv_cve_check.py) tra lỗ hổng đã công bố cho danh sách `tên@phiên_bản`, kèm điểm EPSS và cờ KEV, xuất bảng Markdown. Chỉ dùng thư viện chuẩn của Python và 3 API công khai (OSV, FIRST, CISA).

```
python osv_cve_check.py packages.example.txt npm > ket_qua.md
```

## Ghi chú

Code của hai script, prototype và bản nháp tài liệu được làm với sự hỗ trợ của công cụ AI (Claude Code); phần phân tích, quyết định, chạy thử và kiểm chứng kết quả do tôi thực hiện.
