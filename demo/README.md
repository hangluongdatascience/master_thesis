# Demo tối ưu tuyến logistics

App so sánh NN-Candidate, GA và HGS trên cùng tuyến 2–5 node. Danh sách chọn có 98 node, tức khoảng 10% của 979 node, chia theo tỷ lệ vùng thành Bắc 39, Trung 26, Nam 33. Mỗi vùng có ít nhất một SOC trong mẫu để có thể chọn khi trình diễn. Danh sách chọn tuyến và tập ứng viên của cả ba thuật toán đều lấy từ mẫu 10%, theo vùng của từng vị trí.

## Chạy cục bộ

```powershell
python -m pip install -r demo/requirements.txt
python -m streamlit run demo/app.py --server.address=127.0.0.1
```

Chế độ mặc định dùng 98 mã node ẩn danh và hai ma trận khoảng cách cho mẫu này. Các kịch bản vận hành dùng dữ liệu giả lập. Ở chế độ mặc định, kịch bản vận hành lấy P50 của phân phối giả lập theo phạm vi tuyến và số node. Hai thanh trượt điều chỉnh mức nhiễu Gaussian bổ sung, mặc định 5% cho lượng đơn và 8% cho thời gian. Ba cột hiển thị toàn bộ các bước ngay sau khi chạy. Hai cá thể thắng được nối với bước lai ghép; các thao tác sau có thể là những ví dụ khác trong cùng lần chạy.

## Kiểm chứng nội bộ

Chạy từ thư mục gốc có `data/raw/df_location_encoded.csv`, `data/raw/df_raw_encoded.csv` và `confidential_real_data/real_data/road_distances_full.csv`:

```powershell
$env:THESIS_DEMO_INTERNAL = "1"
python -m streamlit run demo/app.py --server.address=127.0.0.1
```

Chế độ nội bộ lấy mốc P50 lượng đơn và giới hạn thời gian theo nhóm tuyến từ dữ liệu mã hóa, dùng mã hub đã mã hóa và tính tổng quãng đường OSRM có hướng trên các tuyến kết quả. OSRM là chỉ số đối chiếu. Bảng có quãng đường OSRM, tỷ số OSRM/Haversine và chênh lệch mức giảm so với tuyến ban đầu. Các thuật toán vẫn tìm kiếm theo khoảng cách Haversine và các proxy tương ứng.

## Deploy

Giải nén `demo-github.zip` vào repo riêng dành cho demo. Chọn `streamlit_app.py` trong Streamlit Community Cloud. Gói deploy chứa mã node ẩn danh và số liệu khoảng cách của mẫu 98 node. Tọa độ và các file dữ liệu nội bộ chỉ dùng trên PC.
