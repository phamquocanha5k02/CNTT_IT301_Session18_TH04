# Phân tích và thiết kế: bảng kê bưu phẩm Viettel Post

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| **1. Xem các bưu cục** | Không cần nhập thêm | `<stt>. <tên_bưu_cục>: <số_bưu_phẩm> bưu phẩm` cho từng bưu cục. | Bưu cục rỗng: `<tên>: 0 bưu phẩm`. |
| **2. Nhận bưu phẩm** | `office_text` (`str`: `1..k`), `code` (`str`: `VP` + 4 chữ số), `time_text` (`str`: `HH:MM` trong `06:00..21:00`) | `Đã nhận <MÃ> tại bưu cục <Tên>`. | Kiểm tra đúng thứ tự (Bẫy 4): (1) số bưu cục sai -> `Lỗi: Bưu cục phải từ 1 đến <k>`; (2) mã sai -> `Lỗi: Mã bưu phẩm phải có dạng VP và 4 chữ số`; (3) mã trùng ở bất kỳ bưu cục nào -> `Lỗi: Mã bưu phẩm đã có: <MÃ>`; (4) giờ sai -> `Lỗi: Giờ phải có dạng HH:MM từ 06:00 đến 21:00`; (5) giờ sớm hơn bưu phẩm cuối bưu cục đó -> `Lỗi: Giờ nhận không được sớm hơn bưu phẩm cuối của bưu cục (<giờ>)`. |
| **3. Xem bảng kê chung** | Không cần nhập thêm | Bảng kê đã trộn `<stt>. <HH:MM> \| <mã>` và `Tổng <n> bưu phẩm, <c> phép so sánh`. Dữ liệu bưu cục giữ nguyên (Bẫy 3). | Không có bưu cục hoặc mọi bưu cục rỗng (Bẫy 2): `Tổng 0 bưu phẩm, 0 phép so sánh`. Một bưu cục: trả list mới, `0` phép so sánh. |
| **4. Xem bưu phẩm trong khung giờ** | `start_text` (`str`), `end_text` (`str`) | Danh sách bưu phẩm thuộc `[start, end]` (tính cả 2 đầu). | Giờ sai dạng: `Lỗi: Giờ phải có dạng HH:MM từ 06:00 đến 21:00`. `start > end`: `Lỗi: Giờ bắt đầu không được muộn hơn giờ kết thúc`. Không có bưu phẩm nào trong khung: `Không có bưu phẩm trong khung giờ này`. |
| **5. Thoát** | Chọn `5` (`str`) | `Tạm biệt!` rồi dừng vòng lặp. | Không có lỗi. |

## 2. Luồng chương trình

1. Khởi tạo `offices = make_offices()` (list các cặp `(tên_bưu_cục, danh_sách_bưu_phẩm)`).
2. Lặp vô hạn:
   - In menu chính `show_menu()` và đọc `choice`.
   - Bọc xử lý trong `try ... except ValueError as error:` để mọi lỗi in `Lỗi: {error}`.
   - Rẽ nhánh theo `choice`:
     - `"1"`: in tên và số lượng bưu phẩm từng bưu cục.
     - `"2"`: đọc số bưu cục, mã, giờ -> gọi `add_parcel(offices, ...)` -> in xác nhận.
     - `"3"`: gọi `merge_all(offices)` -> in bảng kê chung và dòng tổng kết.
     - `"4"`: đọc `start_text`, `end_text` -> gọi `in_window(offices, ...)` -> in kết quả hoặc thông báo rỗng.
     - `"5"`: in `Tạm biệt!` và `break`.
     - Khác: in `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.`.

## 3. Trộn lần lượt: giải thuật, lưu đồ, chạy tay

- **Giải thuật `merge_all(offices)`:**
  - **B1:** Khởi tạo `merged = []`, `total_comparisons = 0`.
  - **B2:** Duyệt từng `(_, parcels)` trong `offices` theo đúng thứ tự danh sách:
    - Gọi `merged, step_cmp = merge_two(merged, parcels)` (trong `merge_two(left, right)`, so `left[i][0] <= right[j][0]` để cùng giờ luôn lấy `left` trước).
    - Cộng dồn `total_comparisons += step_cmp`.
  - **B3:** Trả về `(merged, total_comparisons)`.

- **Lưu đồ `merge_all`:**
  ```mermaid
  flowchart TD
      A["B1: merged = [], total_cmp = 0"] --> B{"B2: Còn bưu cục tiếp theo?"}
      B -- "Có" --> C["Lấy parcels của bưu cục tiếp theo"]
      C --> D["merged, step_cmp = merge_two(merged, parcels)"]
      D --> E["total_cmp += step_cmp"]
      E --> B
      B -- "Không" --> F["B3: Trả về (merged, total_cmp)"]
  ```

- **Chạy tay trên dữ liệu mẫu `make_offices()`:**
  - Bưu cục 1 (`Cầu Giấy`): `[("07:10", "VP1001"), ("08:40", "VP1004"), ("10:05", "VP1007")]`
  - Bưu cục 2 (`Hà Đông`): `[("07:10", "VP1002"), ("09:00", "VP1005")]`
  - Bưu cục 3 (`Long Biên`): `[("06:55", "VP1003"), ("08:40", "VP1006"), ("11:30", "VP1008")]`

| Sau bưu cục | `merged` | `step_cmp` | Tổng `total_cmp` |
|---|---|---:|---:|
| 1. `Cầu Giấy` (`[]` + 3) | `[VP1001(07:10), VP1004(08:40), VP1007(10:05)]` | **0** | **0** |
| 2. `Hà Đông` (3 + 2) | `[VP1001(07:10), VP1002(07:10), VP1004(08:40), VP1005(09:00), VP1007(10:05)]` | **4** (`07:10<=07:10`, `08:40<=07:10`, `08:40<=09:00`, `10:05<=09:00`) | **4** |
| 3. `Long Biên` (5 + 3) | `[VP1003(06:55), VP1001(07:10), VP1002(07:10), VP1004(08:40), VP1006(08:40), VP1005(09:00), VP1007(10:05), VP1008(11:30)]` | **7** (`07:10<=06:55`, `07:10<=08:40`, `07:10<=08:40`, `08:40<=08:40`, `09:00<=08:40`, `09:00<=11:30`, `10:05<=11:30`) | **11** |

## 4. Quy định cùng giờ

- Ở mỗi bước trộn `merge_two(merged, parcels)`, `merged` chứa toàn bộ bưu phẩm của **các bưu cục đứng trước**, còn `parcels` là bưu cục **đứng sau**.
- Nhờ điều kiện **`<=`** (`left[i][0] <= right[j][0]`), mỗi khi hai bưu phẩm có cùng giờ nhận, phần tử bên `left` (`merged`, tức bưu cục đứng trước) luôn được đưa vào kết quả trước phần tử bên `right` (`parcels`, bưu cục đứng sau).
- Kết hợp với thứ tự duyệt `offices` từ đầu đến cuối, quy tắc cùng giờ được bảo toàn qua mọi bước (ví dụ `VP1001` Cầu Giấy trước `VP1002` Hà Đông ở `07:10`, và `VP1004` Cầu Giấy trước `VP1006` Long Biên ở `08:40`).

## 5. Chi phí khi có k bưu cục

- Giả sử có $k$ bưu cục, mỗi bưu cục có $m$ bưu phẩm ($N = k \cdot m$):
  - Khi trộn tuần tự từng bưu cục vào `merged`:
    - Lần 1 (`0 + m`): chép $m$ phần tử.
    - Lần 2 (`m + m`): chép $2m$ phần tử.
    - ...
    - Lần $k$ (`(k-1)m + m`): chép $km$ phần tử.
  - Tổng số phần tử được chép: $m(1 + 2 + \dots + k) = m \cdot \dfrac{k(k + 1)}{2} \approx \mathbf{\dfrac{k^2 \cdot m}{2}}$ (độ phức tạp $O(k^2 m) = O(k \cdot N)$).
- **Cách trộn khác tốn ít hơn (chia để trị — Balanced k-way / Bottom-up pairwise merge):**
  - Thay vì luôn dồn vào một mảng ngày càng phình to, ta **trộn từng cặp** hai bưu cục cạnh nhau ở mỗi vòng (`(1,2), (3,4), ...` rồi trộn các kết quả lại theo cây nhị phân), hoặc dùng hàng đợi ưu tiên (min-heap kích thước $k$). Số lượt đi qua dữ liệu chỉ còn $\lceil \log_2 k \rceil$ lần thay vì $k$ lần, giảm tổng chi phí từ $O(k \cdot N)$ xuống **$O(N \log k)$**.
