# Danh sách hạn chế
Công cụ tra cứu lịch sử xuất bản Việt Nam, 1954–1975 — giao diện tiếng Việt chạy tĩnh, không cần tài khoản hoặc máy chủ.
 
## Bắt đầu
Mở `index.html` trực tiếp trong Chrome/Edge/Firefox. Tìm bằng tiếng Việt có dấu hoặc không dấu, lọc nhóm lịch sử và trang PDF. Chọn PDF gốc trên máy để mở trang chứng cứ. Nhập `corpus.txt` hoặc `corpus.json` để tra cứu toàn văn OCR; dữ liệu được đọc trong trình duyệt, không tải lên mạng. Chỉ mục tích hợp gồm 932 dòng Mục 5 (3 dòng đầu đối chiếu ảnh, 929 ứng viên OCR chưa hiệu đính), có thể nhập JSON riêng theo cấu trúc trong `data/catalog.csv`.
 
## Tái tạo OCR
1. Cài Python 3.10+, Tesseract 5 với ngôn ngữ Vietnamese (vie) và English (eng); kiểm tra `tesseract --list-langs`.
2. `python -m pip install -r requirements.txt`
3. `python tools/ocr.py "ten-sach.pdf" --workers 4 --out private-data`
4. Nhập file `private-data/corpus.json` hoặc `corpus.txt` vào giao diện. Lệnh có thể chạy lại, giữ các trang đã nhận dạng; không đổi PDF/DPI trong cùng thư mục. `--start 778 --end 844` cho phép ưu tiên Phụ lục II của bản scan được cung cấp. 

## Nguồn và phương pháp
Trần Trọng Đăng Đàn (2000). *Văn hóa, văn nghệ... Nam Việt Nam 1954–1975*. NXB Văn hóa – Thông tin, tái bản lần 2. [Mục lục thư viện](https://phucvu.thuvientphcm.gov.vn/Item/ItemDetail/347838). Bản scan làm việc có 1.100 trang PDF; số trang in khác số trang PDF, không áp dụng một độ lệch cho mọi trang.
Trong bản scan: PDF 778 (trang in 781) là lời dẫn Phụ lục II; PDF 779–780 (trang in 782–783) chép Thông tri 218/CT.75 ngày 28/08/1975; danh mục của tác giả tổng hợp thêm các văn bản năm 1976 và 1977. PDF 780–844 bao gồm danh mục và bảng tra tác giả (kiểm tra từng trang trước khi trích dẫn). Không đồng nhất danh mục tổng hợp với phụ lục nguyên bản của riêng Thông tri 218.
 
Ba nhóm nghiên cứu: 
- 1 — Sách miền Nam bị hạn chế sau 1975 (có nguồn phụ lục II).
- 2 — Nhân Văn – Giai Phẩm (1955–1958): nguồn độc lập cần bổ sung.
- 3 — Sách bị kiểm duyệt ở miền Nam 1954–1975: nguồn độc lập cần bổ sung.

**Giới hạn:** OCR có lỗi dấu và nhận dạng cột; đối chiếu ảnh trang trước khi xác nhận từng mục. Một lần xuất hiện trong sách hoặc kết quả tra toàn văn không phải bằng chứng bị cấm. Chưa xác minh hiệu lực pháp lý hiện hành. Không phát hành lại toàn văn sách trong kho công khai khi chưa xác nhận quyền công bố.
