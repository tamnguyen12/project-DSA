# Log trao đổi với AI (AI Chat Log)

> Tài liệu này ghi lại quá trình sử dụng AI hỗ trợ thiết kế thí nghiệm, viết script sinh dữ liệu, script thống kê và vẽ đồ thị theo đúng quy định của bài tập. Phần cài đặt thuật toán Mergesort (`src/Merge.java`, `src/Insertion.java`) được xây dựng trực tiếp từ nội dung bài giảng *2.2 Mergesort (Sedgewick & Wayne)*.

## 1. Bối cảnh và mục tiêu
- **Chủ đề:** Thực nghiệm tìm giá trị `CUTOFF` tối ưu cho thuật toán Top-Down Mergesort kết hợp Insertion sort trên mảng con kích thước nhỏ.
- **Tài liệu gốc:** Slide bài giảng *Algorithms, 4th Edition — 2.2 Mergesort* (Slides 7, 8, 18, 52) và chủ đề *1.3 Analysis of Algorithms*.

## 2. Các bước đã trao đổi và thực hiện cùng AI
1. **Xác định phương pháp thực nghiệm theo Chủ đề 1.3:**
   - Thảo luận cách tránh sai số đo thời gian trên JVM: chạy warm-up để JIT compiler ổn định, dùng `System.nanoTime()`, tách riêng lớp đếm phép toán (`MergeInstrumented.java`) khỏi lớp đo thời gian thuần (`Merge.java`).
   - Thiết kế thử nghiệm ghép cặp (paired trials) trên cùng bộ dữ liệu và đảo ngẫu nhiên thứ tự chạy các giá trị `CUTOFF` ở mỗi lượt đo.
2. **Xây dựng bộ dữ liệu kiểm thử (`scripts/generate_data.py`):**
   - Tạo 5 phân phối dữ liệu gắn với *Learning Outcomes*: `random`, `sorted`, `reverse`, `nearly_sorted`, `duplicates` ở các kích thước $N = 10{,}000$, $100{,}000$, và $1{,}000{,}000$.
3. **Viết script tổng hợp thống kê và vẽ đồ thị (`scripts/analyze_and_plot.py`):**
   - Tính trung bình (`mean`), độ lệch chuẩn (`std`), trung vị (`median`), khoảng tin cậy 95% (`95% CI`) và phần trăm cải thiện so với `CUTOFF = 1`.
   - Vẽ biểu đồ thời gian chạy theo `CUTOFF`, biểu đồ chuẩn hóa khi tăng $N$, và biểu đồ số phép so sánh / truy cập mảng.
4. **Tổng hợp báo cáo (`REPORT.md`):**
   - Trình bày kết quả đo thực tế trên cấu hình máy cá nhân, so sánh `CUTOFF = 7` (giáo trình cũ) và `CUTOFF = 10` (giáo trình mới) với giá trị tối ưu thực nghiệm.
