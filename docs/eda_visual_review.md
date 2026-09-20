# Rà soát hình trong full_eda_analysis.ipynb

Phạm vi: xem trực tiếp 23 PNG trong `data/processed/eda_full_notebook/figures`, đối chiếu các ô vẽ và helper trong notebook. Đây là đánh giá hình đã xuất, chưa chạy lại notebook. PNG `missing_by_route_length` vẫn dùng nhãn cũ, khác code Q1.2 vừa chỉnh.

## Vấn đề chung

- `figure()` đặt tiêu đề ở y=0.96; `save_and_show()` dùng `tight_layout(rect=(0.025, 0.12, 0.98, 0.87))`. Khoảng cách cố định này làm nhiều hình bị trống phía trên. Bố cục cần tính theo số dòng tiêu đề, nhãn và số panel.
- Tiêu đề dài, nhiều câu thiên về hướng dẫn diễn giải hơn mô tả dữ liệu. Chuyển giới hạn diễn giải xuống ghi chú, dùng tiêu đề ngắn và cụ thể.
- Hình đơn/hai panel cao so với nội dung; grid khi thu về trang luận văn có chữ nhỏ. Chọn kích thước theo nội dung và kiểm tra tại kích thước chèn thực tế.
- Tên biến có dấu gạch dưới xuất hiện ở nhiều nhãn. Cần từ điển nhãn tiếng Việt, đơn vị riêng và xuống dòng có chủ đích.
- Một số nhóm không có ý nghĩa địa lý dùng luân phiên màu vùng, gây nhiễu. Giữ palette nhưng chỉ dùng màu khi thể hiện một nhóm có ý nghĩa.
- Lưới và các điểm pastel nhỏ quá nhạt. Giữ fill, tăng độ rõ của stroke và marker tùy loại hình.
- Phân bố lệch và scatter có ngoại lệ cần thang log/log1p hoặc panel bổ sung. Không bỏ ngoại lệ để làm đẹp; phải ghi rõ phép biến đổi và phạm vi.

## Đánh giá từng hình

| Hình | Vấn đề nhìn thấy | Hướng chỉnh | Ưu tiên |
|---|---|---|---|
| `missing_time_fields` | Nhãn kỹ thuật dài; màu luân phiên không giải thích nhóm; khoảng trắng lớn | Nhãn Chờ/Di chuyển + vị trí bằng tiếng Việt; màu cam/xanh theo thành phần; tỷ lệ và trục 0–100% | Cao |
| `missing_by_route_length` | PNG còn nhãn cũ xoay dài, thiếu tên trục y và n | Chạy code Q1.2 đã sửa; kiểm tra nhãn hai dòng và nhóm cột ở hình thực tế | Cao |
| `time_fields_grid` | Chín panel có tên kỹ thuật; chữ nhỏ khi thu trang; log1p chưa trực quan về giờ | Nhãn vị trí/chặng tiếng Việt; gọn tiêu đề; n và thiếu trong hộp nhỏ; cân nhắc tick theo giờ trên trục log1p | Cao |
| `route_structure` | Nhóm rất nhỏ gần như biến mất; màu luân phiên; hai panel thiếu tiêu đề riêng | Đặt tiêu đề từng panel, màu đơn thống nhất; giữ nhãn số cho nhóm nhỏ, giải thích phạm vi toàn bộ/hợp lệ | Vừa |
| `scope_and_region_nodes` | Hai panel khá rõ nhưng thiếu tên panel; tiêu đề dài, chữ nhỏ | Tiêu đề riêng Phạm vi tuyến / Node theo vùng; giảm chiều cao và rút gọn tiêu đề hình | Vừa |
| `region_od_matrix` | Thứ tự Trung–Bắc–Nam không tự nhiên; nhãn xoay không cần thiết; thiếu hướng đầu/cuối | Sắp Bắc–Trung–Nam ở cả hai trục; nhãn ngang; ghi Vùng đầu / Vùng cuối; ô gần vuông | Vừa |
| `encoded_coordinate_layout` | Điểm nhỏ, nhạt; tỷ lệ hai trục bị kéo giãn theo khung | Tăng marker/viền; cân tỷ lệ trục khi phù hợp với mục đích so sánh tọa độ; tiêu đề ngắn, ghi chú tọa độ biến đổi | Vừa |
| `geo_distance_distribution` | Toàn miền dành nhiều chỗ cho đuôi; nhãn trục dài; panel log vẫn cần hướng dẫn | Rút nhãn và thêm median/P95; giữ toàn miền, làm panel log dễ đọc bằng tick cụ thể | Vừa |
| `order_amount_distribution` | Histogram toàn miền gần như một cột do đuôi rất dài; tick dày | Giữ toàn miền nhỏ bên cạnh panel log chính, hoặc thêm ECDF; thể hiện median/P95 và số giá trị 0 | Cao |
| `total_time_distribution` | Phần lớn trục toàn miền trống; panel log còn vùng trống dài | Cân lại hai panel; thêm phân vị; đặt giới hạn log sát miền quan sát mà không loại dữ liệu | Vừa |
| `key_distributions_grid` | Nhãn tên biến trong code; panel lượng đơn toàn miền hầu như không đọc được | Việt hóa toàn bộ; phân cấp hàng Toàn miền / Log1p; gọn đơn vị; thêm phân vị | Cao |
| `processing_vs_travel` | Hai cột quá rộng trên khung lớn; thiếu n cho hai trung bình | Khung nhỏ gọn hoặc cột ngang; thêm n riêng của thành phần chờ và di chuyển | Vừa |
| `distance_time_by_route_len` | Lặp cùng chuỗi dài ở tiêu đề panel và trục y; màu nhóm dư thừa | Tiêu đề panel ngắn, đơn vị ở trục; màu đơn; gọn grid và nhãn số | Vừa |
| `distance_time_by_soc_count` | Nhóm 4/5 SOC rất ít bản ghi nhưng trung bình được trình bày tương đương nhóm lớn | Thêm n rõ cho từng nhóm, nhấn giới hạn nhóm nhỏ; màu đơn; giảm lặp nhãn | Cao |
| `distance_time_by_route_scope` | Nhãn phạm vi nghiêng và dài lặp lại ở bốn panel | Cột ngang cho cả grid; giữ màu theo phạm vi; tiêu đề và đơn vị ngắn | Vừa |
| `top_20_nodes` | Đọc được thứ hạng nhưng chữ nhỏ khi thu trang; thừa phần phải và khoảng trắng trên | Cân chiều cao theo 20 hàng; giảm khoảng dư trục; legend gọn; nhãn giá trị căn đều | Vừa |
| `soc_hub_frequency_waiting` | Hai cột mỗi panel quá rộng; thiếu tên panel và n chờ | Khung thấp hơn; tiêu đề Tần suất / Thời gian chờ; n quan sát riêng | Vừa |
| `node_relative_position` | Boxplot HUB trải 0–1 nên che đặc tính tập trung ở hai đầu | Dùng phân bố vị trí/ECDF theo HUB và SOC hoặc bổ sung tỷ lệ đầu–giữa–cuối; boxplot hiện tại ít thông tin | Cao |
| `bottleneck_screening` | Phần lớn node dồn thành dải sát 0; marker nhỏ và nhạt; nhãn chỉ cho nhóm tần suất cao | Trục x log với tick số lượt; giữ trục y giờ; tăng marker; chọn ít nhãn cho cả node tần suất cao và chờ cao, tránh chồng chữ | Rất cao |
| `capacity_proxy_distribution` | Đuôi dài, phần lớn khung trống; nhãn công thức quá dài | Panel toàn miền + log hoặc ECDF; chuyển công thức xuống ghi chú; thêm median/P95 | Cao |
| `spearman_correlation` | Nhãn kỹ thuật dài; ô bị kéo ngang; đường chéo và hai nửa lặp thông tin | Nhãn tiếng Việt ngắn; ô vuông; cân nhắc chỉ một tam giác; giữ thang −1 đến 1 | Cao |
| `distance_orders_time_relationships` | Bốn scatter dày, nhạt; đuôi làm nén cụm; legend lặp; tên kỹ thuật và mũi tên dễ bị hiểu thành quan hệ có hướng | Xem xét log1p theo từng cặp, ghi rõ thang; một legend chung; tiêu đề trung tính tiếng Việt; marker/alpha phù hợp | Rất cao |
| `nn_initial_gap` | Histogram gần như một cột ở 0; đuôi hai phía che mức cải thiện thường gặp; panel trung bình chưa thể hiện cơ cấu | Tách tỷ lệ âm/0/dương, thêm ECDF hoặc panel phóng vùng chính kèm toàn miền; trung bình theo node có n | Cao |

## Thứ tự triển khai

1. Sửa helper bố cục và nhãn chung, giữ palette/font; dựng thử một hình đơn, một hình hai panel, một grid và một heatmap để kiểm tra.
2. Sửa hai scatter `bottleneck_screening` và `distance_orders_time_relationships` vì dữ liệu đang bị nén rõ nhất.
3. Sửa biểu đồ lượng đơn, capacity proxy, NN và vị trí node vì dạng hình/thang đo hiện tại che thông tin.
4. Việt hóa grid/heatmap, chuẩn hóa thứ tự vùng, giảm nhãn lặp, thêm n nơi cần.
5. Chạy lại 23 hình, xem từng PNG ở kích thước chèn luận văn; cập nhật notebook và manifest sau khi kiểm tra. Không kết luận bố cục đã đạt chỉ từ code.
