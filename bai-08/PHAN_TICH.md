# Phân tích và thiết kế: kỳ dòng tiền thấp nhất Techcombank

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| 1. Xem dòng tiền từng ngày | Lựa chọn `"1"` (`str`) | `Dòng tiền ròng (triệu đồng): +12, -5, ...` và `Có 15 ngày` | Không có lỗi nhập liệu |
| 2. Chọn giải pháp | `"1"` hoặc `"2"` (`str`, cho phép khoảng trắng) | `Đang dùng giải pháp <1 hoặc 2>` | Khác 1/2: `Lỗi: Giải pháp phải là 1 hoặc 2` (giữ giải pháp cũ) |
| 3. Tìm kỳ thấp nhất | Số ngày `k` (`str` -> `int` `1..n`) | `Kỳ <k> ngày: ngày <s> đến <e>, dòng tiền ròng <tổng có dấu> triệu` | Bẫy 1 (mọi số dương): lấy tổng kỳ đầu làm kỷ lục, không lấy 0. Bẫy 2 (bằng nhau): chọn kỳ sớm nhất. Bẫy 3 (`k=1` → ngày 15, `-20`; `k=15` → ngày 1–15, `-13`). Bẫy 4: hàm trả `None`; CLI in `Lỗi: Số ngày phải là số nguyên từ 1 đến <n>` |
| 4. Tìm cho nhiều độ dài kỳ | Chuỗi cách nhau `;` (`str`, bỏ mục rỗng) | Mỗi độ dài in 1 dòng dạng chức năng 3 theo thứ tự nhập | Không có số nào (vd `;`): `Lỗi: Chưa nhập số ngày nào`. Số thứ `m` sai: `Lỗi: Số thứ <m>: Số ngày phải là số nguyên từ 1 đến <n>` |
| 5. Đo so sánh hai giải pháp | Lựa chọn `"5"` (`str`) | Bảng `n \| giải pháp 1 (ms) \| giải pháp 2 (ms)` cho `n = 2000, 4000, 8000` | Bẫy 5: giải pháp 2 với `n = 300.000`, `k = 100.000` hoàn tất dưới 2 giây |
| 6. Thoát / Lựa chọn khác | `"6"` hoặc chuỗi khác (`str`) | `Tạm biệt!` và kết thúc | Ngoài 1–6: `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 6.` |

## 2. Luồng chương trình

1. Khởi tạo `flows = make_flows()`, mặc định giải pháp 2 (`algo = 2`, `find_fn = choose("2")`).
2. Lặp vô hạn: in menu 1–6 và đọc `choice` (cắt khoảng trắng).
3. Rẽ nhánh theo `choice`:
   - `"1"`: in chuỗi dòng tiền có dấu `+`/`-` và số lượng ngày.
   - `"2"`: in menu phụ 1–2, đọc `which` → `choose(which)` → cập nhật `find_fn`, `algo` và thông báo giải pháp đang dùng; bắt `ValueError` in `Lỗi: <thông báo>`.
   - `"3"`: đọc `k` → `check_days(k, len(flows))` → gọi `find_fn(flows, k)` → `show_period(...)`; bắt `ValueError` in `Lỗi: <thông báo>`.
   - `"4"`: đọc chuỗi → `scan_many(find_fn, flows, text)` → in từng dòng bằng `show_period(...)`; bắt `ValueError` in `Lỗi: <thông báo>`.
   - `"5"`: gọi `benchmark()` và in bảng so sánh thời gian (ms).
   - `"6"`: in `Tạm biệt!` rồi `break`.
   - Khác: báo lựa chọn không hợp lệ.

## 3. Hai giải pháp: ý tưởng, hình, mã giả

**Giải pháp 1 (`worst_period_v1` — cộng lại từng kỳ):**
- **Ý tưởng:** thử từng ngày bắt đầu từ `0` đến `n - k`, mỗi lần tính lại tổng `k` phần tử liên tiếp; giữ tổng nhỏ nhất (so sánh `<` để ưu tiên kỳ sớm nhất).
- **Hình minh họa (`k = 3`):**
```text
Ngày:  1   2   3   4   5   6   7   8  ...
Flow: 12  -5  -8  20  -3 -15  -9 -17  ...
Kỳ 1: [12  -5  -8] = -1   (cộng 3 số)
Kỳ 2:     [-5  -8  20] = +7   (cộng lại 3 số)
Kỳ 3:         [-8  20  -3] = +9   (cộng lại 3 số)
```
- **Mã giả:**
```text
nếu k <= 0 hoặc k > len(flows): trả None
best_start = 1; best_total = sum(flows[0:k])
với start từ 1 đến n - k:
    total = sum(flows[start : start + k])
    nếu total < best_total:
        best_total = total; best_start = start + 1
trả (best_start, best_total)
```

**Giải pháp 2 (`worst_period_v2` — cửa sổ trượt):**
- **Ý tưởng:** tính tổng kỳ đầu 1 lần; mỗi bước trượt sang phải 1 ngày, chỉ **cộng ngày mới vào (`flows[right]`)** và **trừ ngày cũ rơi ra (`flows[right - k]`)**.
- **Hình minh họa (`k = 3`):**
```text
Kỳ 1: [12  -5  -8] = -1
Kỳ 2:  12 [-5  -8  20]  -> -1 - (12) + (20) = +7   (bỏ ngày 1, thêm ngày 4)
Kỳ 3:      -5 [-8  20  -3] -> +7 - (-5) + (-3) = +9 (bỏ ngày 2, thêm ngày 5)
```
- **Kỷ lục ban đầu:** phải là **tổng của kỳ đầu tiên** (`sum(flows[:k])`), **không được là `0`**, vì khi mọi kỳ đều dương (vd `[4, 9, 6]`, `k = 2`), không có tổng nào `< 0`, lấy `0` làm kỷ lục sẽ trả sai kết quả `0` thay vì `(1, 13)`.
- **Công thức đổi `right` (chỉ số từ `0`) sang ngày bắt đầu (từ `1`):** cửa sổ kết thúc ở chỉ số `right` gồm `k` chỉ số `[right - k + 1, ..., right]`, nên ngày bắt đầu tính từ 1 là `start = (right - k + 1) + 1 = right - k + 2`.
- **Mã giả:**
```text
nếu k <= 0 hoặc k > len(flows): trả None
window_sum = sum(flows[0:k])
best_start = 1; best_total = window_sum
với right từ k đến n - 1:
    window_sum = window_sum + flows[right] - flows[right - k]
    nếu window_sum < best_total:
        best_total = window_sum; best_start = right - k + 2
trả (best_start, best_total)
```

## 4. Chạy tay giải pháp 2 với kỳ 3 ngày

| Kỳ | Ngày thêm vào | Ngày bỏ ra | Tổng | Kỷ lục |
|---|---|---|---|---|
| 1 (ngày 1–3) | Khởi tạo ngày 1 (`+12`), 2 (`-5`), 3 (`-8`) | — | `-1` | `(1, -1)` |
| 2 (ngày 2–4) | Ngày 4 (`+20`) | Ngày 1 (`+12`) | `-1 + 20 - 12 = +7` | `(1, -1)` |
| 3 (ngày 3–5) | Ngày 5 (`-3`) | Ngày 2 (`-5`) | `+7 + (-3) - (-5) = +9` | `(1, -1)` |
| 4 (ngày 4–6) | Ngày 6 (`-15`) | Ngày 3 (`-8`) | `+9 + (-15) - (-8) = +2` | `(1, -1)` |
| 5 (ngày 5–7) | Ngày 7 (`-9`) | Ngày 4 (`+20`) | `+2 + (-9) - 20 = -27` | `(5, -27)` |
| 6 (ngày 6–8) | Ngày 8 (`-17`) | Ngày 5 (`-3`) | `-27 + (-17) - (-3) = -41` | `(6, -41)` |

## 5. Số âm và cửa sổ trượt

Cửa sổ trượt **vẫn đúng hoàn toàn khi dữ liệu có số âm**, vì bài toán dùng cửa sổ **độ dài cố định `k`**. Phép cộng và trừ trên số nguyên luôn thỏa tính chất kết hợp/bù trừ bất kể dấu: thêm `flows[right]` và trừ đúng `flows[right - k]` luôn cho tổng chính xác của đúng `k` phần tử hiện tại mà không cần tính đơn điệu theo độ dài cửa sổ (như dạng cửa sổ co giãn).

## 6. So sánh 5 tiêu chí và số đo

| Tiêu chí | Giải pháp 1 (`worst_period_v1`) | Giải pháp 2 (`worst_period_v2`) |
|---|---|---|
| Tốc độ (Big-O) | $O(n \cdot k)$ — chậm khi $n$ và $k$ lớn (tới $O(n^2)$ khi $k \approx n/4$) | $O(n)$ — chỉ 1 phép cộng và 1 phép trừ mỗi bước |
| Bộ nhớ | $O(k)$ tạm nếu cắt lát `flows[s:s+k]` (hoặc $O(1)$ nếu lặp chỉ số) | $O(1)$ (ngoài bộ nhớ tạm của `sum(flows[:k])` ban đầu) |
| Độ dễ đọc | Rất dễ đọc, bám sát phát biểu đề bài | Dễ đọc sau khi nắm công thức `right - k + 2` |
| Dễ bảo trì | Dễ kiểm tra nhanh trên tập dữ liệu nhỏ, ít rủi ro lệch chỉ số | Dễ bảo trì nếu có hàm `v1` đối chiếu kiểm thử tự động |
| Phù hợp bối cảnh | Không phù hợp dữ liệu lịch sử lớn (300.000 ngày) | Rất phù hợp cho lịch sử dài 300.000 ngày, phản hồi tức thì |

**Số đo thực tế chức năng 5:**

| n | Giải pháp 1 (ms) | Giải pháp 2 (ms) |
|---|---|---|
| `n=2000` | `17.2` | `0.40` |
| `n=4000` | `68.6` | `0.77` |
| `n=8000` | `273.7` | `1.53` |

Phiên bản Python, máy đo: Python 3.10.16, Linux x86_64 (nếu cần số đo trực tiếp trên máy cá nhân khi nộp báo cáo, chạy lại chức năng 5 để cập nhật 3 dòng trên).

## 7. Lựa chọn

Chọn **giải pháp 2 (`worst_period_v2` — cửa sổ trượt)** làm giải pháp mặc định. Khi `n` tăng gấp đôi, thời gian của giải pháp 1 tăng gần **4 lần** (đúng đặc trưng $O(n \cdot k)$ với $k = n/4$), trong khi giải pháp 2 chỉ tăng khoảng **2 lần** (đúng tuyến tính $O(n)$), nhanh hơn gần **180 lần** ở `n = 8000` và đáp ứng thoải mái bài toán thực tế `300.000` ngày trong dưới 2 giây. Giải pháp 1 chỉ nên giữ lại để đối chiếu kiểm thử tính đúng đắn trên tập nhỏ.
