# Quy chuẩn trực quan hóa dữ liệu của luận văn

## 1. Mục tiêu thiết kế

Style hiện hành: **pastel fill–stroke**, nền trắng, chữ xám đậm, sans-serif; theo cấu hình mới của người dùng. Quy chuẩn này thay thế palette navy và các màu bão hòa trước đây.

Các hình giữ bố cục hiện đại, tối giản, định hướng thông điệp, lấy cảm hứng từ báo cáo tư vấn chiến lược; không sao chép nhận diện của một tổ chức cụ thể.

Ba nguyên tắc xuyên suốt:

1. Thông điệp trước hình thức: tiêu đề làm rõ câu hỏi hoặc kết luận được dữ liệu hỗ trợ.
2. Giảm nhiễu: chỉ giữ thành phần giúp đọc và so sánh dữ liệu.
3. Nhất quán: cùng nhóm có cùng màu, định dạng số, kiểu chữ và quy ước xuất file.

## 2. Hệ màu

### 2.1. Các cặp fill–stroke

Fill dùng cho vùng tô; stroke dùng cho viền, đường và nhãn cần tương phản.

| Tông | Fill | Stroke |
|---|---|---|
| Xanh dương | `#DCEAF7` | `#7AA6C2` |
| Xanh lá | `#E3F0E8` | `#78A88A` |
| Cam | `#F7E5D6` | `#C6946F` |
| Tím | `#ECE5F6` | `#9A83B8` |
| Xám tham chiếu | `#F4F6F8` | `#B4BEC8` |

Cột và histogram dùng fill nhạt kèm viền cùng tông khoảng 0,65–1,5 pt. Scatter cũng có viền để phân biệt nhóm trên nền trắng. Biểu đồ đường dùng stroke, không dùng fill quá nhạt làm đường.

### 2.2. Quy ước vùng và nhóm

Giữ cả màu nóng và lạnh, với Bắc–Trung–Nam có cặp màu cố định:

| Vùng | Tông | Fill | Stroke |
|---|---|---|---|
| Bắc (`north`) | Xanh dương | `#DCEAF7` | `#7AA6C2` |
| Trung (`middle`) | Cam | `#F7E5D6` | `#C6946F` |
| Nam (`south`) | Xanh lá | `#E3F0E8` | `#78A88A` |

- Dùng cùng cặp màu vùng ở biểu đồ cột, scatter, tọa độ, top node và phân tích theo vùng.
- Tuyến nội vùng dùng màu vùng đó; tuyến liên vùng dùng tím; chưa xác định dùng xám.
- Scatter tuyến phải ghi rõ màu biểu thị vùng hub đầu, không mặc định là vùng của toàn tuyến.
- Nhãn vùng trên heatmap dùng stroke để dễ đọc. Màu ô vẫn mã hóa giá trị số bằng một thang màu chung, không dùng màu phân loại thay cho cường độ.
- Các nhóm không phải vùng có thể dùng xanh dương–cam–tím–xanh lá pastel, nhưng không mặc định mang ý nghĩa địa lý.
- SOC dùng cam; HUB dùng tím. Thời gian chờ/xử lý dùng cam; thời gian di chuyển dùng xanh dương. Luôn có nhãn hoặc legend phù hợp.
- Không bắt buộc nhồi ba màu vào một chuỗi liên tục; histogram một biến có thể dùng một cặp màu mỗi panel. Không tô màu ngẫu nhiên từng bin.

### 2.3. Màu chữ và nền

| Vai trò | Mã màu |
|---|---|
| Chữ chính, tiêu đề, trục | `#2F3A45` |
| Chữ phụ, nguồn | `#6B7785` |
| Đường lưới | `#E3E8ED` |
| Nền | `#FFFFFF` |
| Nhóm tham chiếu | `#F4F6F8` |

### 2.4. Cảnh báo và thang định lượng

- Cam/xanh lá phân biệt nhóm, không mặc định biểu thị xấu/tốt.
- Khi thực sự cần cảnh báo, dùng đỏ pastel fill `#F7E2E2`, stroke `#C98B8B`; đây là cặp bổ sung. Có nhãn/ký hiệu trạng thái, không chỉ dựa vào màu.
- Không dùng nhiều màu cảnh báo trong một hình nếu không cần thiết.
- Heatmap định lượng: trắng → blue fill → blue stroke. Heatmap tương quan: orange stroke → trắng → blue stroke; thang cố định từ −1 đến 1.

## 3. Kiểu chữ và phân cấp

- Font family `sans-serif`; ưu tiên `Helvetica`, `Arial`, `Aptos`, `DejaVu Sans`. Matplotlib chọn font khả dụng đầu tiên; không bắt buộc cài font mới.
- Cỡ chữ mặc định 14 pt.
- Tiêu đề hình/panel 20 pt, đậm.
- Nhãn trục 15 pt; tick mặc định 14 pt.
- Nhãn dữ liệu, legend, annotation 12 pt; nguồn/ghi chú 11 pt.
- Chữ chính, tiêu đề và trục dùng `#2F3A45`.
- Tăng kích thước grid và xuống dòng nhãn dài để tránh chồng chữ; không giảm toàn bộ font xuống quá nhỏ.
- Khi hoàn thiện trong Word/PowerPoint, dùng font sans-serif thống nhất với luận văn.
- Không dùng chữ IN HOA cho toàn bộ tiêu đề; giữ phân cấp rõ giữa tiêu đề, nhãn trục, dữ liệu và nguồn.

## 4. Tiêu đề và thông điệp

Ưu tiên tiêu đề dạng thông điệp khi có bằng chứng, ví dụ:

> GA có ràng buộc duy trì phần lớn mức cải thiện khoảng cách của mô hình distance-only.

Khi chưa đủ bằng chứng, dùng tiêu đề câu hỏi hoặc mô tả trung tính, cụ thể về biến, phạm vi và nhóm so sánh. Tránh chỉ đặt tên chung như “So sánh kết quả các mô hình”.

## 5. Tổ chức EDA và lựa chọn hình

### 5.1. EDA theo câu hỏi

- Mỗi nhóm bắt đầu bằng câu hỏi cụ thể có mã Q1, Q2,...; hình và bảng chỉ rõ đang hỗ trợ câu hỏi nào.
- Trình bày theo thứ tự: câu hỏi → bằng chứng → trả lời định lượng tính từ dữ liệu → giới hạn diễn giải và hàm ý.
- Không chỉ liệt kê trường hoặc loại biểu đồ; không biến tương quan thành nhân quả hay proxy thành chỉ số vận hành đã được xác nhận.
- Các kết luận định lượng phải được tính lại khi chạy notebook, không ghi cứng số liệu vào mã vẽ.

### 5.2. Grid/small multiples

- Nhiều trường liên quan dùng grid 2×2, 2×3 hoặc 3 cột; mỗi panel có tên biến/chỉ báo, đơn vị và số quan sát khi cần.
- Giữ màu nhóm nhất quán giữa các panel. Không ép chung thang đo khi khác đơn vị; ghi rõ panel có thang riêng.
- Phân bố có thể hiển thị toàn miền và log1p; không cắt đuôi hoặc loại ngoại lệ chỉ để hình đẹp.
- Giữ hình riêng bên cạnh grid tổng hợp khi cần chỉnh sửa và chọn đưa vào luận văn.

| Mục đích | Dạng hình ưu tiên |
|---|---|
| So sánh phương pháp/nhóm | Cột ngang hoặc cột đứng |
| Xu hướng thời gian | Đường; cột nếu ít mốc |
| Phân bố | Histogram, box plot, violin plot |
| Quan hệ hai biến | Scatter; trend line chỉ khi phù hợp |
| Cơ cấu | Cột chồng; hạn chế biểu đồ tròn |
| Trade-off | Scatter hoặc Pareto chart |
| Nhiều biến khác đơn vị | Grid với các thang đo riêng |

Hạn chế trục tung kép. Khi hai chỉ tiêu khác đơn vị, ưu tiên panel/grid.

## 6. Định dạng hình

- Nền trắng; không 3D, đổ bóng hoặc gradient trang trí. Heatmap được dùng thang màu liên tục để mã hóa giá trị.
- Bỏ viền trên và phải; trục còn lại màu `#2F3A45`.
- Lưới mảnh, nét đứt, độ trong suốt thấp; chỉ theo hướng hỗ trợ đọc giá trị.
- Trục giá trị của cột bắt đầu từ 0, trừ khi có lý do và ghi chú rõ.
- Sắp xếp cột theo thời gian, quy trình hoặc giá trị; không tùy ý.
- Dùng stroke, nhãn và độ đậm để nhấn mạnh; không quay lại navy bão hòa.
- Baseline/nhóm tham chiếu ưu tiên xám pastel.
- Không dùng legend nếu có thể gắn nhãn trực tiếp; tránh lặp thông tin giữa tiêu đề, legend và trục.

## 7. Định dạng số

- Tiếng Việt: dấu phẩy thập phân, dấu chấm hàng nghìn, ví dụ `16,56%`, `920.523`.
- Khoảng cách: hai chữ số thập phân khi so sánh mô hình; một chữ số khi minh họa xu hướng.
- Phần trăm: tối đa hai chữ số thập phân; runtime chọn độ chính xác phù hợp.
- Ghi đơn vị trên trục, tiêu đề panel hoặc nhãn.
- Số ước tính dùng `~`, từ “ước tính” hoặc ghi chú rõ.

## 8. Nguồn và ghi chú

Mỗi hình trong luận văn có số/tên hình, nguồn dữ liệu và ghi chú về phạm vi, đơn vị, mẫu hoặc quy ước tính khi cần.

Ví dụ:

> Nguồn: Tác giả tổng hợp từ dữ liệu nghiên cứu đã biến đổi.

Không gộp chuỗi khác phạm vi mà không ghi chú; phân biệt doanh thu toàn ngành với doanh thu trên bốn sàn lớn, số sản phẩm với số đơn hàng, bản ghi tuyến với chuyến xe thực tế.

## 9. Biểu đồ kết quả mô hình

- Historical: xám pastel.
- Nearest Neighbor: xanh dương pastel.
- GA distance-only: tím pastel, ghi rõ ablation.
- GA capacity-time: xanh lá pastel; mô hình chính có nhãn/viền rõ hơn.
- Tuyến hoặc chỉ tiêu xấu đi: đỏ pastel cảnh báo.

Mô hình chính được nhấn mạnh hơn ablation bằng nhãn và stroke. Không gọi kết quả heuristic distance-only là cận tối ưu có chứng minh.

## 10. Kích thước và xuất file

- Hình đơn khoảng `14 × 9 inch`; top 20 cột ngang khoảng `14 × 12 inch`.
- Hai panel khoảng `15 × 9 inch`.
- Grid 2×2 khoảng `16 × 13 inch`; 2×3 khoảng `19 × 12 inch`; 3×3 khoảng `19 × 16 inch`.
- Chỉnh `figsize` ngay tại ô hình theo nhãn và kích thước chèn thực tế; kiểm tra lại khả năng đọc khi thu về trang A4.
- PNG tối thiểu 300 DPI, nền trắng; xuất kèm SVG để chỉnh vector.
- Tên file chữ thường, dấu gạch dưới, mô tả đúng nội dung.
- Không ghi đè hình có ý nghĩa khác; cập nhật năm/phạm vi trong tên khi cần.

## 11. Cấu hình Matplotlib chuẩn

```python
import matplotlib.pyplot as plt

TEXT = "#2F3A45"
BLUE_FILL = "#DCEAF7"
BLUE_STROKE = "#7AA6C2"
GREEN_FILL = "#E3F0E8"
GREEN_STROKE = "#78A88A"
ORANGE_FILL = "#F7E5D6"
ORANGE_STROKE = "#C6946F"
PURPLE_FILL = "#ECE5F6"
PURPLE_STROKE = "#9A83B8"
GRAY_FILL = "#F4F6F8"
WHITE = "#FFFFFF"

plt.rcParams.update({
    "font.family": "sans-serif",
    "font.sans-serif": ["Helvetica", "Arial", "Aptos", "DejaVu Sans"],
    "font.size": 14,
    "axes.titlesize": 20,
    "axes.titleweight": "bold",
    "axes.labelsize": 15,
    "axes.labelcolor": TEXT,
    "axes.edgecolor": TEXT,
    "axes.titlecolor": TEXT,
    "xtick.color": TEXT,
    "ytick.color": TEXT,
    "text.color": TEXT,
    "figure.facecolor": WHITE,
    "axes.facecolor": WHITE,
})
```

Ví dụ cột: `ax.bar(x, y, color=BLUE_FILL, edgecolor=BLUE_STROKE, linewidth=1.3)`.

## 12. Checklist

- [ ] Tiêu đề chỉ rõ câu hỏi hoặc thông điệp được dữ liệu hỗ trợ.
- [ ] Có đơn vị, phạm vi và số quan sát khi cần.
- [ ] Đúng các cặp fill–stroke; Bắc–Trung–Nam nhất quán.
- [ ] Font và cỡ chữ đúng cấu hình; nhãn grid không chồng nhau.
- [ ] Scatter tuyến ghi rõ màu theo vùng hub đầu.
- [ ] Mô hình chính được nhấn rõ, ablation được gọi đúng.
- [ ] Không 3D, gradient trang trí hoặc nhiễu không cần thiết.
- [ ] Có nguồn/ghi chú, số theo định dạng tiếng Việt.
- [ ] Không đánh đồng sản phẩm, đơn hàng, bản ghi tuyến và chuyến xe.
- [ ] PNG 300 DPI và SVG; vẫn đọc được khi chèn vào trang A4.
