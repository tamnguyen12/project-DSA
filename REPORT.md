## 1. Thiết kế thí nghiệm

### Cấu hình máy chạy thử
* CPU: 11th Gen Intel Core i7-11800H @ 2.30GHz (8 nhân, 16 luồng)
* RAM: 16 GB
* Hệ điều hành: Windows 11
* Java: Java 21.0.10 LTS (64-Bit Server VM)
* Python: 3.13.5 (`pandas 2.2.3`, `numpy 2.3.5`, `matplotlib 3.11.2`) dùng để sinh dữ liệu và vẽ biểu đồ

### Cài đặt thuật toán
* [Merge.java](src/Merge.java) và [Insertion.java](src/Insertion.java): giữ đúng cấu trúc hàm `merge()`, `sort()`, `less()`, `exch()` từ các slide 7, 8, 18 và 52. Khi `cutoff = 1`, điều kiện `hi <= lo + cutoff - 1` trở thành `hi <= lo` (Mergesort thuần, không gọi Insertion sort).
* [MergeInstrumented.java](src/MergeInstrumented.java): tách riêng để đếm số phép so sánh, số lần truy cập mảng, số lần gọi `merge` và `Insertion.sort`. Mình tách khỏi `Merge.java` để các biến đếm không làm chậm thời gian đo thực tế.

### Bộ dữ liệu và cách đo
Dữ liệu được sinh cố định với `seed = 2026` bằng `scripts/generate_data.py`, gồm 5 phân phối ở các kích thước $N \in \{10{,}000;\; 100{,}000;\; 1{,}000{,}000\}$:
* `random`: số nguyên ngẫu nhiên đều trong $[0, 10N)$.
* `sorted`: mảng tăng dần.
* `reverse`: mảng giảm dần.
* `nearly_sorted`: mảng tăng dần có tráo ngẫu nhiên cục bộ khoảng 1% phần tử trong phạm vi $\pm 10$ vị trí.
* `duplicates`: chỉ gồm 20 giá trị phân biệt lặp lại nhiều lần.

Để hạn chế sai số khi đo trên JVM (Chủ đề 1.3):
1. Chạy trước 10 vòng warm-up trên mảng 20,000 phần tử để JIT compiler ổn định trước khi bắt đầu tính giờ.
2. Thử 23 giá trị `CUTOFF` từ `1` đến `50` (`1..16`, `18`, `20`, `24`, `28`, `32`, `40`, `50`) trên cùng một bản sao dữ liệu đầu vào.
3. Lặp 30 lần với $N = 10{,}000$, 20 lần với $N = 100{,}000$ và 10 lần với $N = 1{,}000{,}000$. Ở mỗi lượt, thứ tự chạy các `CUTOFF` được xáo ngẫu nhiên (`Collections.shuffle`) để tránh nhiễu do nhiệt độ CPU hay Garbage Collector.
4. Sau mỗi lần sắp xếp đều kiểm tra `Insertion.isSorted()` để chắc chắn kết quả đúng.

---

## 2. Kết quả và phân tích

### Tổng hợp thời gian chạy

| $N$ | Phân phối | `CUTOFF` tốt nhất | Mean tốt nhất (ms) | Std (ms) | `CUTOFF=1` (ms) | `CUTOFF=7` (ms) | `CUTOFF=10` (ms) | Giảm so với `CUTOFF=1` |
|---:|---|---:|---:|---:|---:|---:|---:|---:|
| 10,000 | `random` | 11 | 1.257 | 0.046 | 1.502 | 1.292 | 1.269 | 16.31% |
| 10,000 | `sorted` | 40 | 0.470 | 0.068 | 0.848 | 0.643 | 0.597 | 44.56% |
| 10,000 | `reverse` | 8 | 0.729 | 0.024 | 0.854 | 0.731 | 0.804 | 14.55% |
| 10,000 | `nearly_sorted` | 50 | 0.447 | 0.019 | 0.791 | 0.622 | 0.562 | 43.53% |
| 10,000 | `duplicates` | 13 | 0.944 | 0.049 | 1.169 | 0.991 | 0.951 | 19.21% |
| 100,000 | `random` | 20 | 16.743 | 0.777 | 18.878 | 17.164 | 17.242 | 11.31% |
| 100,000 | `sorted` | 50 | 5.772 | 0.582 | 9.098 | 7.194 | 7.236 | 36.56% |
| 100,000 | `reverse` | 4 | 8.577 | 0.341 | 9.484 | 8.645 | 8.649 | 9.57% |
| 100,000 | `nearly_sorted` | 50 | 5.778 | 0.473 | 9.275 | 7.272 | 7.358 | 37.70% |
| 100,000 | `duplicates` | 14 | 11.201 | 0.546 | 13.344 | 11.534 | 11.438 | 16.05% |
| 1,000,000 | `random` | 11 | 354.739 | 20.074 | 397.979 | 372.245 | 360.438 | 10.86% |
| 1,000,000 | `sorted` | 32 | 203.095 | 17.611 | 285.820 | 266.524 | 231.570 | 28.94% |
| 1,000,000 | `reverse` | 2 | 258.854 | 30.987 | 282.537 | 269.945 | 277.697 | 8.38% |
| 1,000,000 | `nearly_sorted` | 32 | 193.531 | 4.780 | 283.117 | 229.221 | 231.796 | 31.64% |
| 1,000,000 | `duplicates` | 14 | 244.906 | 8.422 | 268.159 | 247.175 | 247.656 | 8.67% |

### Trên mảng ngẫu nhiên (`random`) và so sánh 7 với 10

![Mergesort Runtime vs CUTOFF N=1000000 Random](figures/cutoff_vs_time_N1000000_random.png)

![Normalized Runtime Across Sizes](figures/scaling_normalized_random.png)

Ở $N = 1{,}000{,}000$ trên mảng ngẫu nhiên, `CUTOFF = 11` cho thời gian trung bình thấp nhất (354.74 ms, giảm 10.86% so với `CUTOFF = 1`). `CUTOFF = 10` đạt 360.44 ms, nhanh hơn khá rõ so với `CUTOFF = 7` (372.25 ms). Xu hướng tương tự cũng xuất hiện ở $N = 10{,}000$ (`11` nhanh nhất với 1.257 ms, tiếp theo là `10` với 1.269 ms rồi mới đến `7` với 1.292 ms). Điều này giải thích tại sao bản giáo trình mới nâng ngưỡng khuyến nghị từ 7 lên khoảng 10: trên CPU đời mới có bộ nhớ đệm L1/L2 lớn và trình tối ưu của Java 21, vòng lặp ngắn của Insertion sort chạy nhanh hơn chi phí đệ quy và chép mảng phụ `aux[]`.

Nhìn trên đồ thị chuẩn hóa, đường thời gian chạy tạo một vùng đáy khá phẳng quanh `CUTOFF = 8..16`, sau đó mới tăng dần khi `CUTOFF` vượt quá 20.

Một điểm thú vị ở $N = 100{,}000$: các giá trị `CUTOFF = 7, 10, 11` cho kết quả gần sát nhau vì $100{,}000 / 2^{14} \approx 6.1$, nên cả ba ngưỡng đều dừng đệ quy ở cùng một tầng của cây nhị phân ($16{,}384$ mảng con). Còn ở $N = 1{,}000{,}000$ ($1{,}000{,}000 / 2^{17} \approx 7.63$), `CUTOFF = 7` và `CUTOFF = 10` rơi vào hai tầng khác nhau nên độ chênh lệch lộ ra rõ hơn.

### Ảnh hưởng của đặc điểm dữ liệu đầu vào

![Distributions N=100000](figures/cutoff_distributions_N100000.png)

![Distributions N=1000000](figures/cutoff_distributions_N1000000.png)

* Với `sorted` và `nearly_sorted`, `CUTOFF` càng lớn (32–50) thời gian chạy càng giảm (tới 28.9% – 44.6%). Insertion sort xử lý mảng gần như đã có thứ tự chỉ trong $O(k)$ bước mà không tốn công chép `aux[]`.
* Với `reverse`, `CUTOFF` tối ưu tụt xuống rất thấp (2–8). Do mảng sắp ngược là trường hợp tồi nhất $O(k^2)$ của Insertion sort, tăng `CUTOFF` lên cao sẽ làm tổng thời gian tệ đi nhanh chóng.
* Với `duplicates`, điểm tối ưu ổn định quanh 13–14, nhỉnh hơn mảng `random` một chút vì khi gặp khóa bằng nhau, `less(a[j], a[j-1])` trả về `false` nên không phải đổi chỗ.

### Đối chiếu bằng số phép so sánh và truy cập mảng ($N = 100{,}000$)

![Operation Counts N=100000](figures/operation_counts_N100000.png)

| Phân phối | `CUTOFF` | Số phép so sánh | Số truy cập mảng | Số lần gọi `merge` | Số lần gọi `Insertion` |
|---|---:|---:|---:|---:|---:|
| `random` | 1 | 1,536,299 | 9,748,310 | 99,999 | 0 |
| `random` | 7 / 10 / 11 | 1,557,856 | 9,227,708 | 16,383 | 16,384 |
| `random` | 20 | 1,639,748 | 9,603,176 | 8,191 | 8,192 |
| `random` | 50 | 2,382,263 | 13,946,262 | 2,047 | 2,048 |
| `sorted` | 1 | 853,904 | 8,383,520 | 99,999 | 0 |
| `sorted` | 50 | 648,464 | 5,696,928 | 2,047 | 2,048 |
| `reverse` | 1 | 815,024 | 8,305,760 | 99,999 | 0 |
| `reverse` | 50 | 2,941,040 | 19,848,288 | 2,047 | 2,048 |

Với dữ liệu `random`, khi đặt `CUTOFF` trong khoảng `7..11`, số phép so sánh tăng khoảng 1.4%, nhưng đổi lại số lần gọi `merge()` giảm từ 99,999 xuống còn 16,383 và tổng số lần truy cập mảng giảm hơn 520,000 lần (do bỏ được vòng lặp chép `aux[k] = a[k]` ở các tầng dưới). Nếu đẩy `CUTOFF` lên 50, số phép so sánh và truy cập mảng của Insertion sort tăng vọt lên 2.38 triệu và 13.95 triệu, kéo thời gian chạy chậm lại.

---

## 4. Kết luận

Trên cấu hình máy thử nghiệm (Intel Core i7-11800H, Windows 11, Java 21) với cài đặt Mergesort từ bài giảng, `CUTOFF = 11` (hoặc vùng 10–14) cho hiệu năng tốt nhất trên dữ liệu ngẫu nhiên. Kết quả thực nghiệm cho thấy `CUTOFF = 10` (giáo trình mới) phù hợp hơn `CUTOFF = 7` (giáo trình cũ) trên phần cứng và JVM hiện đại.

Nếu biết trước dữ liệu đầu vào gần như đã sắp xếp thì có thể chọn `CUTOFF` lớn hơn (hoặc kết hợp thêm kiểm tra `if (!less(a[mid+1], a[mid])) return;` ở Slide 20), còn nếu có khả năng gặp dữ liệu sắp ngược thì nên giữ `CUTOFF` nhỏ quanh 8–11 để tránh chi phí $O(k^2)$ của Insertion sort.
