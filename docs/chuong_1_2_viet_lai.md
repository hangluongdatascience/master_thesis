# BẢN THẢO VIẾT LẠI CHƯƠNG 1 VÀ CHƯƠNG 2

**Tên đề tài:** Ứng dụng tính toán tiến hóa vào bài toán tối ưu tuyến đường cho nhà cung cấp dịch vụ vận chuyển đơn hàng thương mại điện tử

> Ghi chú biên tập: Bản thảo này được viết lại dựa trên nội dung luận văn hiện tại, mã nguồn thực nghiệm trong dự án và bảng tổng hợp các nghiên cứu liên quan. Các phần mô tả dữ liệu, công thức phạt cụ thể, cấu hình thuật toán và kết quả thực nghiệm chi tiết nên được trình bày ở Chương 3–5 để tránh trùng lặp.

# CHƯƠNG 1. GIỚI THIỆU ĐỀ TÀI

## 1.1. Lý do chọn đề tài

Sự phát triển nhanh của thương mại điện tử làm thay đổi đồng thời quy mô, tần suất và yêu cầu thời gian của hoạt động vận chuyển hàng hóa. Khác với mô hình bán lẻ truyền thống, đơn hàng thương mại điện tử thường có kích thước nhỏ, phát sinh phân tán theo không gian và biến động mạnh theo thời gian. Nhà cung cấp dịch vụ logistics vì vậy phải xử lý một lượng lớn đơn hàng trong thời gian ngắn, đồng thời duy trì khả năng theo dõi hành trình, tỷ lệ giao thành công và chất lượng dịch vụ trên phạm vi địa lý rộng.

Tại Việt Nam, Cục Thương mại điện tử và Kinh tế số cho biết quy mô thị trường thương mại điện tử năm 2024 đã vượt 25 tỷ USD, tăng khoảng 20% so với năm 2023 [1]. Ở phạm vi bốn sàn bán lẻ trực tuyến lớn gồm Shopee, TikTok Shop, Lazada và Tiki, Metric ghi nhận tổng giá trị giao dịch năm 2025 đạt 429,7 nghìn tỷ đồng và sản lượng khoảng 3.941,6 triệu sản phẩm, lần lượt tăng 34,75% và 15,23% so với năm 2024 [2]. Mặc dù hai chỉ tiêu trên có phạm vi đo lường khác nhau — quy mô toàn thị trường và giao dịch trên bốn sàn — chúng cùng phản ánh áp lực tăng trưởng đối với hạ tầng xử lý và vận chuyển đơn hàng.

![Quy mô thị trường B2C và sản lượng giao dịch giai đoạn 2020–2025](figures/ecommerce_b2c_market_2020_2025.png)

**Hình 1.1.** Quy mô thị trường thương mại điện tử B2C và sản lượng giao dịch giai đoạn 2020–2025. Nguồn: tổng hợp từ các báo cáo thị trường; số liệu giữa các năm có thể khác nhau về phạm vi thống kê.

Xét theo dòng di chuyển của một đơn hàng, quy trình logistics thương mại điện tử có thể được khái quát thành ba giai đoạn. Ở giai đoạn *first-mile*, hàng hóa được tiếp nhận từ nhà bán và đưa đến điểm thu gom hoặc cơ sở phân loại đầu tiên. Ở giai đoạn *middle-mile*, hàng được vận chuyển giữa các kho phân loại, trung tâm khai thác và kho phát trong mạng lưới của doanh nghiệp. Ở giai đoạn *last-mile*, đơn hàng rời kho phát cuối để được giao đến người nhận. Ba giai đoạn có quan hệ phụ thuộc: chậm trễ hoặc mất cân bằng ở một mắt xích có thể lan truyền đến các công đoạn phía sau.

Trong phạm vi luận văn, middle-mile được lựa chọn làm đối tượng nghiên cứu vì đây là lớp kết nối các vùng khai thác của mạng lưới. Việc lựa chọn node trung gian quyết định hàng hóa phải đi qua đâu, tổng quãng đường giữa các cơ sở là bao nhiêu và khối lượng xử lý được phân bố như thế nào. Nghiên cứu về thiết kế mạng lưới middle-mile cũng cho thấy bài toán không chỉ liên quan đến chi phí vận chuyển, mà còn liên quan đến thời gian chờ, tần suất điều phối và yêu cầu lead time [3]. Vì vậy, một tuyến ngắn nhất về mặt địa lý chưa chắc là tuyến phù hợp nhất về mặt vận hành.

Trong thực tế, các tuyến lịch sử hình thành từ nhiều quyết định vận hành tại từng thời điểm. Tuyến đã từng được sử dụng có ưu điểm là ổn định và dễ triển khai lại, nhưng không đồng nghĩa với việc vẫn còn phù hợp khi lưu lượng đơn, vị trí node hoặc điều kiện khai thác thay đổi. Việc duy trì tuyến lịch sử mà không đánh giá các phương án thay thế có thể dẫn đến ba hạn chế. Thứ nhất, tuyến có thể chứa các chặng vòng địa lý. Thứ hai, hàng hóa có thể tiếp tục đi qua một node có mức tải lịch sử cao trong khi tồn tại node khác cùng vùng. Thứ ba, quyết định dựa hoàn toàn trên kinh nghiệm khó khảo sát có hệ thống không gian tổ hợp tạo bởi nhiều lựa chọn node và thứ tự di chuyển.

Bài toán của luận văn do đó không dừng ở việc sắp xếp lại một tập điểm cố định. Với mỗi tuyến, hub đầu và hub cuối được giữ nguyên nhằm bảo toàn nguồn gửi và đích nhận; các vị trí trung gian được phép lựa chọn node thay thế trong cùng vùng vận hành. Mỗi phương án cần được đánh giá đồng thời theo khoảng cách và các chỉ báo vận hành suy ra từ dữ liệu lịch sử. Không gian nghiệm tăng theo số vị trí và số node ứng viên, khiến phương pháp vét cạn nhanh chóng trở nên không khả thi.

Trong hệ phân loại metaheuristic, **tính toán tiến hóa** (*Evolutionary Computation — EC*) thuộc nhóm phương pháp tìm kiếm dựa trên quần thể (*population-based metaheuristics*). Thay vì cải thiện duy nhất một nghiệm tại mỗi thời điểm, EC duy trì nhiều nghiệm ứng viên và lặp lại các cơ chế chọn lọc, tái tổ hợp và biến đổi để khám phá không gian tìm kiếm. Cách tiếp cận này phù hợp với bài toán đang xét vì nghiệm có cấu trúc rời rạc, không gian lựa chọn lớn và hàm mục tiêu có thể kết hợp nhiều thành phần mà không đòi hỏi đạo hàm. Luận văn nghiên cứu bài toán dưới góc nhìn tính toán tiến hóa và sử dụng **thuật toán di truyền** (*Genetic Algorithm — GA*) làm phương pháp hiện thực hóa cụ thể. Sự phân biệt này bảo đảm thuật ngữ “tính toán tiến hóa” mô tả hướng tiếp cận tổng quát của đề tài, trong khi “GA” mô tả thuật toán được xây dựng và thực nghiệm.

Từ các lập luận trên, đề tài “Ứng dụng tính toán tiến hóa vào bài toán tối ưu tuyến đường cho nhà cung cấp dịch vụ vận chuyển đơn hàng thương mại điện tử” được thực hiện nhằm xây dựng một quy trình tái cấu trúc tuyến middle-mile dựa trên dữ liệu. Kết quả nghiên cứu hướng đến việc cung cấp thêm cơ sở định lượng cho quyết định lựa chọn node trung gian, thay vì thay thế hoàn toàn các quy tắc nghiệp vụ hoặc quyết định điều phối của doanh nghiệp.

## 1.2. Phát biểu vấn đề nghiên cứu

Mỗi bản ghi tuyến lịch sử được biểu diễn dưới dạng một chuỗi node logistics có thứ tự:

\[
r^{H}=(v_s,v_1,v_2,\ldots,v_m,v_t),
\]

trong đó \(v_s\) là hub đầu, \(v_t\) là hub cuối và \(v_1,\ldots,v_m\) là các node logistics trung gian. Hai đầu mút \(v_s\) và \(v_t\) được giữ cố định. Tại vị trí trung gian thứ \(i\), thuật toán được phép lựa chọn một node thuộc tập ứng viên \(C_i\), được hình thành từ các node cùng vùng với node lịch sử ở vị trí tương ứng. Phương án mới có dạng:

\[
r=(v_s,x_1,x_2,\ldots,x_m,v_t), \qquad x_i\in C_i.
\]

Như vậy, biến quyết định bao gồm cả việc **lựa chọn node trung gian** và, thông qua các toán tử tìm kiếm, khả năng thay đổi cấu trúc thứ tự khi điều kiện vùng cho phép. Phương án mới cần giảm tổng khoảng cách nhưng không được đánh giá tách rời khỏi các dấu hiệu về tải xử lý và thời gian vận hành. Trong mã nguồn hiện tại, ba thành phần được quy đổi về một hàm đánh giá có trọng số:

\[
F(r)=D(r)+\lambda_C P_C(r)+\lambda_T P_T(r),
\]

trong đó \(D(r)\) là tổng khoảng cách địa lý; \(P_C(r)\) là mức phạt liên quan đến tải đơn hàng so với năng lực xử lý đại diện của node; \(P_T(r)\) là mức phạt liên quan đến thời gian ước lượng của tuyến; \(\lambda_C\) và \(\lambda_T\) là các hệ số điều chỉnh mức đánh đổi. Các đại lượng năng lực và thời gian trong luận văn được ước lượng từ dữ liệu lịch sử nên được xem là **biến đại diện** (*proxy*), không phải công suất thiết kế hoặc cam kết thời gian chính thức của doanh nghiệp.

Cách phát biểu phù hợp cho bài toán là: **bài toán tái cấu trúc tuyến middle-mile thông qua lựa chọn các node logistics trung gian**. Bài toán có liên hệ với TSP, VRP và bài toán định vị–định tuyến, nhưng không hoàn toàn đồng nhất với các mô hình cổ điển này. TSP truyền thống tìm một chu trình đi qua một tập điểm cố định; VRP truyền thống phân khách hàng cho nhiều phương tiện và xây dựng một tập tuyến xuất phát từ depot. Trong luận văn, đơn vị tối ưu là từng tuyến lịch sử, hai đầu mút được cố định, số vị trí trung gian được kế thừa từ tuyến đầu vào và mỗi vị trí có tập node ứng viên theo vùng. Do đó, gọi bài toán chỉ là TSP hoặc “sắp xếp lại tuyến” sẽ không phản ánh đầy đủ quyết định thay thế node.

Đầu vào của quy trình gồm dữ liệu tuyến lịch sử, tọa độ node, vùng của node, khối lượng đơn hàng và các trường thời gian quan sát. Đầu ra là một tuyến đề xuất cho từng bản ghi cùng các chỉ số đánh giá như khoảng cách, giá trị hàm mục tiêu, mức phạt và thời gian chạy. Tuyến lịch sử và Nearest Neighbor được sử dụng làm đường cơ sở để xác định mức cải thiện tương đối của phương pháp tiến hóa.

## 1.3. Mục tiêu nghiên cứu

### 1.3.1. Mục tiêu tổng quát

Xây dựng và đánh giá một phương pháp thuộc hướng tính toán tiến hóa, được hiện thực hóa bằng thuật toán di truyền, nhằm hỗ trợ tái cấu trúc tuyến middle-mile cho nhà cung cấp dịch vụ logistics thương mại điện tử trong điều kiện giữ cố định hub đầu–cuối và cho phép lựa chọn node trung gian thay thế theo vùng.

### 1.3.2. Mục tiêu cụ thể

Để đạt được mục tiêu tổng quát, luận văn thực hiện các mục tiêu cụ thể sau:

1. Phân tích cấu trúc, chất lượng và đặc điểm phân bố của dữ liệu tuyến middle-mile lịch sử.
2. Xây dựng hai đường cơ sở gồm tuyến lịch sử và Nearest Neighbor giữ cố định hub đầu–cuối.
3. Xây dựng biểu diễn nghiệm và các toán tử tiến hóa phù hợp với tập ứng viên node theo từng vị trí.
4. Xây dựng phiên bản tối ưu khoảng cách và mở rộng hàm đánh giá bằng thành phần phạt capacity và thời gian.
5. Hiệu chỉnh cấu hình thuật toán và các hệ số phạt trên tập dữ liệu mẫu 10% được lấy ngẫu nhiên với hạt giống cố định.
6. Thực nghiệm cấu hình được lựa chọn trên toàn bộ tập tuyến hợp lệ và so sánh với các đường cơ sở.
7. Phân tích sự đánh đổi giữa khoảng cách và các chỉ báo vận hành, đồng thời nhận diện các trường hợp phương pháp đề xuất làm tuyến xấu đi.

## 1.4. Câu hỏi nghiên cứu

Luận văn tập trung trả lời các câu hỏi sau:

**RQ1.** Phương pháp dựa trên tính toán tiến hóa có thể giảm khoảng cách của tuyến middle-mile so với việc giữ nguyên tuyến lịch sử hay không?

**RQ2.** Khi so sánh với Nearest Neighbor trong điều kiện giữ cố định hub đầu–cuối, phương pháp đề xuất tạo ra khác biệt như thế nào về chất lượng tuyến và chi phí tính toán?

**RQ3.** Việc bổ sung capacity penalty và time penalty ảnh hưởng như thế nào đến khoảng cách và các chỉ báo vận hành đại diện của tuyến được đề xuất?

**RQ4.** Những đặc điểm nào của dữ liệu hoặc cấu trúc tuyến thường xuất hiện trong các trường hợp thuật toán không cải thiện, hoặc làm tăng khoảng cách so với tuyến lịch sử?

## 1.5. Đối tượng nghiên cứu

Đối tượng nghiên cứu của luận văn gồm:

- Bài toán tái cấu trúc tuyến middle-mile với hai đầu mút cố định và các node trung gian có thể được thay thế theo vùng;
- Dữ liệu lịch sử về tuyến, vị trí địa lý, vùng, khối lượng đơn và thời gian tại các node/chặng;
- Các phương pháp tối ưu tổ hợp gồm tuyến lịch sử, Nearest Neighbor và thuật toán thuộc hướng tính toán tiến hóa;
- Cơ chế xử lý các mục tiêu hoặc ràng buộc mềm bằng hàm phạt.

Đơn vị phân tích và tối ưu trong luận văn là **một bản ghi tuyến lịch sử**, không phải toàn bộ mạng lưới hoặc lịch điều phối đồng thời của tất cả phương tiện.

## 1.6. Phạm vi nghiên cứu

### 1.6.1. Phạm vi dữ liệu

Luận văn sử dụng dữ liệu lịch sử do bài toán cung cấp, gồm khoảng 920 nghìn bản ghi tuyến trước bước lọc. Các tuyến không đủ hai node hoặc không thể xác định đầy đủ thông tin cần thiết được loại khỏi tập thực nghiệm. Việc tiền xử lý, thống kê số lượng bản ghi còn lại và phân tích thiếu dữ liệu được trình bày ở Chương 3.

### 1.6.2. Phạm vi bài toán

Luận văn giữ cố định hub đầu và hub cuối của mỗi tuyến. Node trung gian chỉ được lựa chọn từ tập ứng viên cùng vùng được xác định từ dữ liệu. Phạm vi này chưa xét đồng thời các quyết định về đội xe, lịch khởi hành, phân bổ tài xế, tồn kho, chi phí mở hoặc đóng cơ sở và tương tác tải giữa nhiều tuyến chạy cùng thời điểm.

Khoảng cách giữa hai node được tính bằng công thức Haversine từ kinh độ và vĩ độ. Đây là khoảng cách cung lớn trên bề mặt Trái Đất, không phản ánh đầy đủ mạng đường bộ, tình trạng giao thông, loại phương tiện, phí cầu đường hoặc giới hạn tải trọng. Vì vậy, kết quả khoảng cách nên được hiểu là thước đo địa lý nhất quán phục vụ so sánh mô hình, chưa phải quãng đường điều phối cuối cùng.

Capacity proxy được ước lượng từ phân bố khối lượng đơn lịch sử đi qua node; time proxy được xây dựng từ thời gian chờ và thời gian di chuyển quan sát, có cơ chế thay thế khi thiếu cặp node. Các proxy này phục vụ đánh giá tương đối trong nghiên cứu và không nên được diễn giải như năng lực thiết kế hoặc cam kết SLA chính thức.

### 1.6.3. Phạm vi phương pháp

Luận văn tập trung vào một quy trình tính toán tiến hóa được hiện thực hóa bằng GA với quần thể nghiệm, tournament selection, lai ghép theo vị trí, đột biến thay thế/hoán đổi, elitism và repair. Nghiên cứu không tuyên bố đề xuất một họ thuật toán tiến hóa mới và không nhằm chứng minh tối ưu toàn cục. Mục tiêu là đánh giá tính phù hợp của một cấu hình tiến hóa có thể giải thích và triển khai trên dữ liệu ứng dụng quy mô lớn.

## 1.7. Phương pháp nghiên cứu

Luận văn kết hợp nghiên cứu tài liệu, phân tích dữ liệu và thực nghiệm tính toán. Trước hết, các công trình về VRP, phương pháp chính xác, heuristic, metaheuristic dựa trên quỹ đạo, phương pháp dựa trên quần thể, tính toán tiến hóa và neural combinatorial optimization được tổng hợp để xác định nền tảng lý thuyết và vị trí của bài toán. Tiếp theo, dữ liệu lịch sử được khám phá và tiền xử lý để xây dựng tuyến, từ điển tọa độ, ánh xạ vùng và các thống kê vận hành đại diện.

Về thực nghiệm, luận văn xây dựng hai đường cơ sở. Historical baseline giữ nguyên tuyến đầu vào và do đó có mức cải thiện bằng 0 theo định nghĩa. Nearest Neighbor baseline giữ nguyên hai hub đầu–cuối, sau đó lần lượt chọn node gần nhất trong tập node trung gian lịch sử chưa được thăm. Phương pháp tiến hóa mở rộng không gian tìm kiếm bằng cách cho phép lựa chọn node thay thế cùng vùng.

Quy trình hiệu chỉnh được thực hiện trên mẫu ngẫu nhiên 10% của tập tuyến hợp lệ với `random_state` cố định nhằm bảo đảm khả năng tái lập. Sau khi lựa chọn cấu hình dựa trên sự đánh đổi giữa chất lượng nghiệm, mức phạt và thời gian chạy, mô hình được đánh giá trên toàn bộ dữ liệu. Kết quả được phân tích bằng thống kê mô tả, phân bố mức cải thiện, tỷ lệ tuyến được cải thiện, thời gian xử lý và phân tích các trường hợp bất lợi.

## 1.8. Đóng góp của luận văn

Các đóng góp chính của luận văn gồm:

1. Phát biểu bài toán tái cấu trúc tuyến middle-mile ở mức tuyến, với hub đầu–cuối cố định và node trung gian có tập ứng viên theo vùng, qua đó phân biệt bài toán với TSP/VRP cổ điển.
2. Xây dựng quy trình thực nghiệm có thể tái lập gồm tiền xử lý dữ liệu, hai đường cơ sở, phương pháp tiến hóa, hiệu chỉnh trên tập mẫu và đánh giá trên toàn bộ dữ liệu.
3. Xây dựng hàm đánh giá kết hợp khoảng cách với capacity penalty và time penalty dựa trên các proxy lịch sử; đồng thời công khai giới hạn diễn giải của các proxy này.
4. Đánh giá phương pháp trên tập dữ liệu lịch sử quy mô lớn và phân tích không chỉ giá trị trung bình mà cả các trường hợp tuyến không được cải thiện.
5. Cung cấp cơ sở thực nghiệm cho các hướng mở rộng như khoảng cách đường bộ, penalty thích nghi, tìm kiếm lân cận lai ghép và tối ưu nhiều mục tiêu.

Các đóng góp trên mang tính ứng dụng và thực nghiệm. Luận văn không khẳng định GA được sử dụng vượt trội các bộ giải VRP hiện đại trên benchmark chuẩn, bởi mô hình bài toán, không gian nghiệm và điều kiện đánh giá không đồng nhất.

## 1.9. Bố cục của luận văn

Ngoài phần mở đầu, tài liệu tham khảo và phụ lục, luận văn gồm sáu chương. Chương 1 trình bày lý do chọn đề tài, vấn đề nghiên cứu, mục tiêu, câu hỏi, phạm vi, phương pháp và đóng góp. Chương 2 tổng hợp các hướng nghiên cứu liên quan và trình bày cơ sở lý thuyết về đồ thị, TSP/VRP, khoảng cách Haversine, Nearest Neighbor, tính toán tiến hóa, GA và hàm phạt. Chương 3 phân tích yêu cầu, mô hình hóa bài toán, mô tả dữ liệu và quy trình tiền xử lý. Chương 4 trình bày thiết kế thuật toán, cấu hình thí nghiệm, hiệu chỉnh tham số và quy trình chạy trên dữ liệu đầy đủ. Chương 5 báo cáo, so sánh và thảo luận kết quả. Chương 6 tổng kết các phát hiện, giới hạn của nghiên cứu và hướng phát triển.

# CHƯƠNG 2. TỔNG QUAN NGHIÊN CỨU VÀ CƠ SỞ LÝ THUYẾT

## 2.1. Tổng quan bài toán tối ưu tuyến trong logistics

Phần này không lặp lại các số liệu tăng trưởng thị trường đã trình bày ở Chương 1, mà tập trung làm rõ đặc điểm tính toán của hoạt động logistics thương mại điện tử và các biến số chi phối quyết định thiết kế tuyến.

### 2.1.1. Bối cảnh logistics thương mại điện tử

Logistics thương mại điện tử là một hệ thống xử lý dòng hàng có số lượng giao dịch lớn nhưng đơn vị hàng hóa thường nhỏ và phân tán. Nhu cầu có thể thay đổi theo giờ, ngày, khu vực, chiến dịch khuyến mại và hành vi người dùng. Đặc điểm này làm cho bài toán vận hành khác với trường hợp nhu cầu ổn định: tuyến hợp lý trong một giai đoạn chưa chắc tiếp tục phù hợp ở giai đoạn khác; một node có thể trở thành điểm nghẽn khi lưu lượng tăng; và yêu cầu rút ngắn thời gian giao hàng có thể làm thay đổi cách phân bổ dòng hàng trong toàn mạng lưới.

Từ góc độ khoa học máy tính, tối ưu tuyến trong bối cảnh này có ba đặc trưng. Thứ nhất, không gian quyết định mang tính tổ hợp vì mỗi tuyến có nhiều phương án lựa chọn và sắp xếp node. Thứ hai, chất lượng nghiệm được quyết định bởi nhiều tiêu chí có đơn vị khác nhau, chẳng hạn kilômét, thời gian và mức tải tương đối. Thứ ba, dữ liệu thực tế không phải lúc nào cũng cung cấp đầy đủ tham số vận hành, vì vậy mô hình thường phải sử dụng các ước lượng hoặc proxy và cần diễn giải kết quả thận trọng.

Tối ưu trong môi trường ứng dụng do đó không chỉ là tìm giá trị nhỏ nhất của một công thức. Một phương pháp còn cần đáp ứng khả năng chạy trên nhiều bản ghi, cho kết quả có thể tái lập, giải thích được nguyên nhân cải thiện hoặc suy giảm, và cho phép bổ sung ràng buộc khi dữ liệu tốt hơn. Đây là lý do luận văn lựa chọn thiết kế thực nghiệm theo nhiều lớp: đường cơ sở đơn giản để kiểm chứng, phiên bản tối ưu khoảng cách để tách tác động của không gian tìm kiếm, sau đó mới bổ sung các thành phần phạt vận hành.

### 2.1.2. Mạng lưới vận chuyển middle-mile

Mạng lưới middle-mile có thể được xem là một đồ thị gồm các cơ sở logistics và các liên kết vận chuyển giữa chúng. Node có thể là trung tâm phân loại, kho trung chuyển hoặc kho phát; edge biểu diễn khả năng di chuyển hàng hóa giữa hai node. Một đơn hàng hoặc một lô hàng được đưa từ điểm đầu của tuyến qua một số node trung gian trước khi tới điểm bàn giao cho mạng lưới phát cuối.

Middle-mile có hai chức năng quan trọng. Chức năng thứ nhất là **kết nối không gian**, tức chuyển hàng giữa các khu vực trong mạng lưới. Chức năng thứ hai là **hợp nhất và phân tách dòng hàng**, tức gom các đơn có hướng đi tương tự thành lô vận chuyển và phân loại lại tại các node. Hai chức năng tạo ra sự đánh đổi: tăng mức gom hàng có thể giảm chi phí vận chuyển trên đơn vị sản phẩm, nhưng việc chờ đủ tải hoặc đi qua thêm node có thể kéo dài lead time. Greening, Dahan và Erera [3] mô hình hóa mạng lưới middle-mile với nguồn và đích cố định, đồng thời cho thấy ràng buộc lead time có thể làm thay đổi cấu trúc hợp nhất, tần suất điều phối và chi phí.

Trong luận văn, mạng lưới không được tối ưu đồng thời ở cấp toàn cục. Thay vào đó, mỗi tuyến lịch sử được xem là một đường đi có hai đầu mút cố định. Tại từng vị trí trung gian, một tập node cùng vùng được sử dụng làm tập ứng viên. Cách mô hình hóa này kế thừa cấu trúc vận hành từ dữ liệu, giới hạn không gian tìm kiếm theo quy tắc vùng và tạo điều kiện áp dụng cùng một thuật toán cho số lượng lớn bản ghi. Đổi lại, phương án tốt nhất cho từng tuyến riêng lẻ chưa chắc tạo thành phương án tối ưu toàn mạng lưới, bởi nhiều tuyến có thể cùng chuyển tải sang một node mà không được mô phỏng tương tác đồng thời.

Một điểm cần phân biệt là “node cùng vùng” chỉ là điều kiện ứng viên trong mô hình, không bảo đảm hai node tương đương hoàn toàn về chức năng. Nếu dữ liệu vùng không phản ánh cấp kho, khả năng xử lý hoặc tính tương thích dịch vụ, tập ứng viên có thể chứa phương án không phù hợp về nghiệp vụ. Vì vậy, kết quả của luận văn nên được xem là danh sách phương án định lượng cần được kiểm tra thêm, không phải mệnh lệnh điều phối tự động.

### 2.1.3. Các yếu tố ảnh hưởng đến thiết kế tuyến

**Khoảng cách.** Khoảng cách là thành phần dễ định lượng nhất và thường có quan hệ với nhiên liệu, thời gian di chuyển và mức sử dụng phương tiện. Trong luận văn, khoảng cách Haversine giúp so sánh nhất quán giữa các phương án khi chỉ có tọa độ địa lý. Tuy nhiên, tối thiểu hóa khoảng cách tuyệt đối có thể ưu tiên một node gần về đường chim bay nhưng không thuận lợi về đường bộ hoặc vận hành.

**Thời gian.** Thời gian tuyến gồm thời gian di chuyển trên các chặng và thời gian chờ/xử lý tại node. Hai tuyến có khoảng cách tương tự vẫn có thể khác nhau đáng kể về thời gian nếu đi qua node có độ trễ cao. Đối với dữ liệu thiếu cặp quan sát, việc ước lượng thời gian từ khoảng cách là cần thiết nhưng làm tăng sai số mô hình. Do đó, time penalty trong luận văn phản ánh rủi ro vượt một ngưỡng lịch sử hơn là một time window chính thức.

**Năng lực xử lý.** Năng lực của node ảnh hưởng đến khả năng tiếp nhận, phân loại và chuyển tiếp hàng. Nếu lượng đơn đi qua vượt quá năng lực, thời gian chờ và nguy cơ chậm tuyến có thể tăng. Tuy nhiên, dữ liệu hiện tại không chứa công suất thiết kế theo ca hoặc theo thời điểm. Luận văn vì vậy ước lượng capacity proxy từ phân vị cao của lượng đơn lịch sử qua node và sử dụng mức vượt tương đối làm penalty. Biến này hỗ trợ so sánh nhưng không thay thế dữ liệu công suất thực.

**Cấu trúc mạng lưới.** Vị trí địa lý, phân vùng, cấp chức năng và mức kết nối của node quyết định các tuyến khả dĩ. Một node gần không nhất thiết có liên kết vận chuyển trực tiếp; ngược lại, một node xa hơn có thể nằm trên hành lang vận tải chính. Mô hình của luận văn sử dụng đồ thị đầy đủ ngầm định từ tọa độ và giới hạn ứng viên theo vùng, do đó chưa biểu diễn tường minh tính khả dụng của từng lane.

**Chi phí vận hành.** Chi phí thực tế có thể gồm nhiên liệu, nhân công, phí đường bộ, chi phí khai thác node, chi phí chậm cam kết và chi phí cơ hội của công suất. Do không có đầy đủ dữ liệu tiền tệ, luận văn không xây dựng hàm chi phí tài chính trực tiếp. Hàm đánh giá sử dụng khoảng cách và penalty chuẩn hóa như các tín hiệu thay thế. Đây là lựa chọn phù hợp với dữ liệu hiện có nhưng cần tránh diễn giải một kilômét giảm được thành một mức tiết kiệm tiền cụ thể khi chưa có mô hình quy đổi.

Năm yếu tố trên cho thấy thiết kế tuyến là bài toán đánh đổi. Tối ưu đơn mục tiêu theo khoảng cách cung cấp một mốc rõ ràng, trong khi việc bổ sung penalty làm giảm xu hướng lựa chọn phương án ngắn nhưng có dấu hiệu bất lợi về vận hành. Vai trò cụ thể của từng thành phần và hệ số được kiểm chứng bằng thực nghiệm thay vì giả định trước rằng một cấu hình luôn tốt hơn trong mọi trường hợp.

## 2.2. Các hướng nghiên cứu liên quan

### 2.2.1. Nền tảng VRP và các phương pháp chính xác

Dantzig và Ramser [4] đặt nền móng cho Vehicle Routing Problem thông qua bài toán điều phối xe chở xăng từ một terminal đến nhiều trạm có nhu cầu và giới hạn sức chứa. Công trình cho thấy routing không chỉ là tìm một chu trình ngắn, mà còn phải phân chia nhu cầu cho nhiều chuyến dưới ràng buộc capacity. Từ nền tảng này, VRP phát triển thành một họ bài toán lớn với nhiều biến thể về số depot, time window, pickup–delivery, chu kỳ phục vụ và cấu trúc mạng lưới [5].

Nhóm phương pháp chính xác hướng tới nghiệm tối ưu kèm chứng nhận hoặc cận tối ưu. Kolen, Rinnooy Kan và Trienekens [6] phát triển Branch-and-Bound cho VRP with Time Windows. Desrochers, Desrosiers và Solomon [7] sử dụng set-partitioning và column generation, trong đó mỗi cột tương ứng với một tuyến khả thi; bài toán định giá được giải dưới dạng đường đi ngắn nhất có ràng buộc thời gian và sức chứa. Công trình này giải tối ưu các instance 100 khách hàng, là bước tiến đáng kể tại thời điểm công bố. Các hướng Branch-and-Cut và Branch-Cut-and-Price tiếp tục tăng cường mô hình bằng bất đẳng thức hợp lệ, sinh cột và kỹ thuật phân nhánh [8], [9].

Ưu điểm của phương pháp chính xác là tính chặt chẽ và khả năng xác nhận chất lượng nghiệm. Hạn chế chính là chi phí tính toán tăng nhanh theo kích thước và độ phức tạp ràng buộc. Đối với luận văn, nhóm công trình này cung cấp nền tảng mô hình hóa và một đối chứng quan trọng: ràng buộc có thể được nhúng trực tiếp để chỉ sinh nghiệm khả thi, trong khi phương pháp tiến hóa có thể cho phép nghiệm trung gian chưa tốt và định hướng tìm kiếm bằng penalty. Mục tiêu xử lý hàng trăm nghìn tuyến ứng dụng khiến việc giải một mô hình nguyên lớn cho từng bản ghi không phải lựa chọn chính của nghiên cứu.

### 2.2.2. Heuristic xây dựng và cải thiện cục bộ

Heuristic xây dựng tạo nghiệm bằng chuỗi quyết định đơn giản. Clarke và Wright [10] đề xuất Savings Algorithm, bắt đầu từ phương án phục vụ riêng từng khách hàng rồi ghép các tuyến nếu phép ghép tạo ra mức tiết kiệm và vẫn thỏa ràng buộc. Solomon [11] phát triển các heuristic chèn cho VRPTW, trong đó vị trí chèn phải xét đồng thời chi phí tuyến và tính khả thi của lịch phục vụ. Những phương pháp này nhanh, dễ diễn giải và thường được dùng để tạo nghiệm ban đầu.

Local search cải thiện một nghiệm bằng các phép biến đổi lân cận như đổi chỗ, di chuyển hoặc tái kết nối một số cạnh. Savelsbergh [12] nghiên cứu k-interchange cho bài toán có time window và tập trung giảm chi phí kiểm tra tính khả thi của move. Nhược điểm chung của heuristic tham lam và local search đơn là phụ thuộc nghiệm khởi tạo và dễ dừng tại cực trị địa phương.

Nearest Neighbor được lựa chọn làm baseline trong luận văn vì có nguyên lý trực quan, chi phí thấp và trực tiếp phản ánh mục tiêu giảm khoảng cách. Tuy nhiên, baseline chỉ sắp xếp lại các node trung gian đã có của tuyến lịch sử, trong khi GA được phép lựa chọn node thay thế. Vì hai phương pháp hoạt động trên hai không gian tìm kiếm khác nhau, kết quả so sánh cần được diễn giải như so sánh hai chiến lược ra quyết định, không phải kiểm định thuần túy về hiệu quả của cơ chế tìm kiếm trên cùng một không gian nghiệm.

### 2.2.3. Metaheuristic dựa trên quỹ đạo

Metaheuristic dựa trên quỹ đạo duy trì và cải thiện một nghiệm hiện tại, đồng thời bổ sung cơ chế để thoát khỏi cực trị địa phương. Osman [13] khảo sát các chiến lược Simulated Annealing và Tabu Search cho VRP, cho phép quá trình tìm kiếm không bị giới hạn ở các bước cải thiện tức thời. Gendreau, Hertz và Laporte [14] đề xuất TABUROUTE với thao tác lấy một khách hàng khỏi tuyến và chèn sang tuyến khác; đặc biệt, tìm kiếm được phép đi qua nghiệm không khả thi dưới kiểm soát để mở rộng khả năng khám phá.

Xu và Kelly [15] kết hợp Tabu Search với mô hình network flow và penalty thích nghi cho vi phạm capacity. Hệ số phạt được điều chỉnh theo trạng thái tìm kiếm thay vì cố định từ đầu. Taillard và cộng sự [16] mô hình hóa soft time windows bằng cách cho phép trễ và cộng chi phí phạt vào hàm mục tiêu. Hai công trình có liên hệ trực tiếp với luận văn vì chứng minh penalty là một cơ chế phổ biến để biến mức vi phạm thành áp lực tối ưu hóa. Khác biệt là luận văn hiệu chỉnh trước rồi giữ cố định \(\lambda_C\) và \(\lambda_T\) trong từng cấu hình thực nghiệm; penalty thích nghi được dành cho hướng phát triển.

Các hướng Variable Neighborhood Search và Adaptive Large Neighborhood Search mở rộng tìm kiếm bằng nhiều cấu trúc lân cận. Bräysy [17] thay đổi có hệ thống giữa các neighborhood cho VRPTW. Ropke và Pisinger [18] phát triển ALNS, trong đó xác suất sử dụng các toán tử phá và tái tạo được cập nhật từ hiệu quả lịch sử. Những nghiên cứu này cho thấy chất lượng của metaheuristic hiện đại thường đến từ sự phối hợp giữa nhiều operator, cơ chế thích nghi và local improvement, thay vì chỉ một quy tắc đơn lẻ.

### 2.2.4. Metaheuristic dựa trên quần thể và tính toán tiến hóa

Nhóm phương pháp dựa trên quần thể duy trì đồng thời nhiều nghiệm ứng viên. Ant Colony Optimization xây dựng nghiệm dựa trên thông tin pheromone và heuristic; Gambardella, Taillard và Agazzi [19] sử dụng hai colony phối hợp cho VRPTW để lần lượt giảm số xe và thời gian di chuyển. Particle Swarm Optimization vốn hoạt động trong không gian liên tục nên khi áp dụng cho CVRP cần cơ chế biểu diễn và giải mã từ hạt sang tuyến; Ai và Kachitvichyanukul [20] cho thấy representation có ảnh hưởng lớn đến hiệu quả của phương pháp. ACO và PSO đều là population-based metaheuristics, nhưng không phải thuật toán tiến hóa theo nghĩa hẹp của GA.

Trong dòng nghiên cứu tiến hóa, Prins [21] đề xuất một evolutionary algorithm cho CVRP sử dụng *giant tour* không chứa dấu phân tách chuyến, sau đó áp dụng thủ tục Split và local search. Thiết kế này minh họa vai trò trung tâm của biểu diễn nghiệm: crossover hoạt động trên permutation khách hàng, còn decoder chịu trách nhiệm tạo các tuyến thỏa capacity. Nagata, Bräysy và Dullaert [22] phát triển memetic algorithm sử dụng Edge Assembly Crossover cho VRPTW. Offspring có thể vi phạm capacity hoặc time window, sau đó được đánh giá bằng penalty và sửa bằng local search. Đây là tiền lệ gần nhất với luận văn về sự kết hợp giữa tìm kiếm tiến hóa, nghiệm trung gian chưa khả thi, capacity penalty, time penalty và repair.

Vidal và cộng sự [23] đề xuất Hybrid Genetic Algorithm cho các bài toán multi-depot và periodic VRP, kết hợp bề rộng khám phá của quần thể, cải thiện lân cận mạnh và quản lý đa dạng. Phiên bản HGS-CVRP mã nguồn mở của Vidal [24] tiếp tục duy trì quần thể khả thi/không khả thi, penalty thích nghi, local search và neighborhood SWAP*. Các kết quả này phản ánh xu hướng chủ đạo của evolutionary routing hiện đại: GA thường được lai ghép với decoder, local search, diversity management và constraint handling.

Phương pháp trong luận văn có thiết kế nhẹ hơn HGS hoặc memetic algorithm. Mỗi nhiễm sắc thể biểu diễn trực tiếp dãy node trung gian; gene tại vị trí \(i\) phải thuộc tập ứng viên \(C_i\). Quần thể được cập nhật bằng tournament selection, lai ghép theo gene, đột biến thay thế hoặc hoán đổi, elitism và repair. Lựa chọn này ưu tiên khả năng giải thích và triển khai hàng loạt. Do không có local search chuyên biệt, diversity management hoặc penalty thích nghi, thuật toán không được định vị như một bộ giải VRP trạng thái nghệ thuật.

### 2.2.5. Hướng nghiên cứu cho bài toán quy mô lớn

Khi quy mô tăng, nút thắt không chỉ nằm ở số thế hệ mà còn ở chi phí đánh giá và kích thước neighborhood. Toth và Vigo [25] đề xuất Granular Tabu Search, chỉ xem xét một tập cạnh hoặc move có triển vọng để giảm khối lượng tìm kiếm. Accorsi và Vigo [26] phát triển FILO cho CVRP quy mô lớn bằng Iterated Local Search, neighborhood giới hạn, cấu trúc dữ liệu tăng tốc và Selective Vertex Caching. FILO được thử nghiệm trên các bộ dữ liệu lên đến 30.000 khách hàng. FILO2 tiếp tục xử lý các nút thắt xuất hiện ở quy mô cực lớn và báo cáo thí nghiệm đến một triệu khách hàng [27].

Cần phân biệt quy mô trong các nghiên cứu này với dữ liệu của luận văn. FILO/FILO2 tối ưu một instance có rất nhiều khách hàng, còn luận văn xử lý rất nhiều bản ghi tuyến nhưng mỗi tuyến có số node tương đối nhỏ. Thách thức của luận văn vì vậy thiên về **throughput trên số lượng instance** hơn là tìm kiếm trên một instance khổng lồ. Dù vậy, các nguyên tắc như tiền tính toán lookup, tái sử dụng thống kê, giới hạn tập ứng viên và tránh đánh giá lặp vẫn có giá trị trực tiếp.

### 2.2.6. Học sâu và học tăng cường cho bài toán định tuyến

Một hướng nghiên cứu khác là học trực tiếp chính sách xây dựng nghiệm. Pointer Network của Vinyals, Fortunato và Jaitly [28] sử dụng attention như một con trỏ đến phần tử đầu vào, cho phép sinh chuỗi chỉ số có độ dài phụ thuộc instance. Bello và cộng sự [29] thay thế nhu cầu nhãn tối ưu bằng policy gradient, sử dụng độ dài tour như tín hiệu thưởng. Nazari và cộng sự [30] mở rộng hướng này sang VRP với đặc trưng động như nhu cầu còn lại và action masking để ngăn hành động không khả thi.

Kool, van Hoof và Welling [31] sử dụng kiến trúc attention và REINFORCE với greedy rollout baseline cho nhiều bài toán định tuyến. POMO của Kwon và cộng sự [32] khai thác nhiều điểm bắt đầu tương đương để sinh nhiều trajectory và giảm phương sai huấn luyện. Ưu điểm tiềm năng của neural construction là thời gian suy luận nhanh sau khi huấn luyện và khả năng học heuristic từ phân bố instance. Hạn chế là nhu cầu huấn luyện, chi phí dữ liệu, khả năng suy giảm khi phân bố hoặc kích thước kiểm thử khác dữ liệu huấn luyện, và khó tích hợp một số quy tắc nghiệp vụ không ổn định.

Luận văn không lựa chọn neural construction vì mục tiêu hiện tại là xây dựng một phương pháp có thể chạy trực tiếp trên từng tuyến mà không cần giai đoạn huấn luyện mô hình và không phụ thuộc giả định các instance đến từ cùng một phân bố học được. Tuy nhiên, nhóm nghiên cứu này là hướng mở rộng tiềm năng khi có dữ liệu lớn, ổn định và tập đánh giá ngoài phân bố phù hợp.

### 2.2.7. Các biến thể VRP và vị trí của bài toán luận văn

Các biến thể VRP được hình thành khi bổ sung những quyết định hoặc ràng buộc khác nhau. CVRP bổ sung nhu cầu và sức chứa phương tiện [4]; VRPTW bổ sung cửa sổ thời gian [11]; soft time windows cho phép trễ với penalty [16]; multi-depot và periodic VRP bổ sung quyết định depot hoặc chu kỳ phục vụ [23]. Location-Routing Problem kết hợp quyết định lựa chọn cơ sở với quyết định xây tuyến [33].

Bài toán luận văn có một số nét gần LRP vì tồn tại quyết định lựa chọn node, nhưng không phải LRP đầy đủ: các cơ sở đã tồn tại, không có chi phí mở/đóng, khách hàng không được gán đồng thời cho depot và mô hình không tối ưu toàn mạng lưới. Bài toán cũng có nét gần shortest path/TSP vì đánh giá một chuỗi node, nhưng tập node không cố định và đường đi không khép kín. Vì vậy, định vị phù hợp nhất là một bài toán tái cấu trúc tuyến middle-mile có lựa chọn node trung gian theo vùng, được xây dựng riêng từ dữ liệu và yêu cầu nghiệp vụ của nghiên cứu.

### 2.2.8. Tổng hợp khoảng trống nghiên cứu

Tổng quan tài liệu cho thấy bốn kết luận. Thứ nhất, các mô hình VRP cổ điển cung cấp nền tảng chặt chẽ nhưng không trùng với cấu trúc đầu vào của luận văn. Thứ hai, heuristic và metaheuristic cho thấy sự đánh đổi giữa tốc độ, chất lượng và khả năng bảo đảm tối ưu. Thứ ba, nghiên cứu tiến hóa hiện đại nhấn mạnh representation, diversity, local search và constraint handling; penalty cho nghiệm vi phạm đã được sử dụng rộng rãi. Thứ tư, ở quy mô lớn, thiết kế triển khai và chi phí đánh giá có vai trò không kém lựa chọn metaheuristic.

Khoảng trống mà luận văn xử lý không phải là thiếu một thuật toán giải CVRP nói chung. Khoảng trống nằm ở việc xây dựng và kiểm chứng một quy trình tái cấu trúc tuyến phù hợp với dữ liệu doanh nghiệp: giữ nguyên hai đầu mút, cho phép thay node trung gian trong cùng vùng, sử dụng proxy lịch sử khi thiếu công suất chính thức, và đánh giá trên số lượng lớn tuyến thực tế. Phương pháp đề xuất kế thừa tư tưởng quần thể và penalty từ literature nhưng điều chỉnh biểu diễn nghiệm theo cấu trúc vị trí–vùng của dữ liệu.

**Bảng 2.1. Tổng hợp các dòng nghiên cứu và liên hệ với luận văn**

| Dòng nghiên cứu | Đại diện | Điểm cốt lõi | Vai trò đối với luận văn |
|---|---|---|---|
| Phương pháp chính xác | Branch-and-Bound, Branch-and-Price, Branch-and-Cut | Cận chặt, nghiệm tối ưu, hard constraints | Nền tảng mô hình hóa; không chọn làm phương pháp chính do throughput dữ liệu |
| Heuristic cổ điển | Savings, insertion, Nearest Neighbor | Xây nghiệm nhanh bằng quy tắc cục bộ | Baseline và tham chiếu cho khởi tạo |
| Metaheuristic quỹ đạo | SA, Tabu Search, VNS, ALNS | Thoát cực trị địa phương, nhiều neighborhood | Cơ sở cho penalty, infeasible search và operator adaptation |
| Population-based | ACO, PSO | Duy trì nhiều ứng viên, cơ chế tương tác quần thể | Phân biệt với nhánh evolutionary computation |
| Evolutionary computation | GA, memetic algorithm, HGS | Chọn lọc, tái tổ hợp, biến đổi, diversity và repair | Hướng phương pháp chính; GA là hiện thực cụ thể |
| Large-scale routing | Granular TS, FILO, FILO2 | Giới hạn neighborhood, caching, tăng tốc đánh giá | Gợi ý thiết kế triển khai quy mô lớn |
| Neural construction/RL | Pointer Network, Attention Model, POMO | Học chính sách sinh tuyến từ dữ liệu | Hướng đối chiếu và phát triển tương lai |

## 2.3. Cơ sở lý thuyết

### 2.3.1. Lý thuyết đồ thị và biểu diễn tuyến

Một đồ thị được ký hiệu là \(G=(V,E)\), trong đó \(V\) là tập đỉnh và \(E\) là tập cạnh. Trong bài toán logistics, đỉnh tương ứng với node logistics; cạnh tương ứng với một liên kết di chuyển có thể được gán trọng số như khoảng cách, thời gian hoặc chi phí.

Một đường đi từ \(v_0\) đến \(v_k\) là dãy đỉnh \((v_0,v_1,\ldots,v_k)\) sao cho mỗi cặp liên tiếp có liên kết. Với trọng số khoảng cách \(d_{ij}\), tổng độ dài đường đi là:

\[
D(r)=\sum_{i=0}^{k-1}d(v_i,v_{i+1}).
\]

Trong luận văn, các cạnh không được cung cấp dưới dạng mạng đường bộ tường minh. Nếu hai node có tọa độ hợp lệ, khoảng cách giữa chúng có thể được tính, tương đương một đồ thị đầy đủ ngầm định. Tập ứng viên theo vùng giới hạn các giá trị gene có thể nhận, nhưng không phải là ma trận cho phép/cấm lane vận chuyển.

Tuyến lịch sử có cấu trúc \((v_s,v_1,\ldots,v_m,v_t)\). Nhiễm sắc thể chỉ lưu các node trung gian \((x_1,\ldots,x_m)\); hàm dựng tuyến ghép lại \(v_s\) và \(v_t\). Biểu diễn này bảo đảm hai đầu mút không bị thay đổi bởi lai ghép hoặc đột biến.

### 2.3.2. Bài toán TSP và VRP

Traveling Salesman Problem yêu cầu tìm một chu trình có tổng chi phí nhỏ nhất, đi qua mỗi thành phố đúng một lần và quay về điểm xuất phát. Với biến nhị phân \(x_{ij}\), mục tiêu thường được viết:

\[
\min \sum_{i}\sum_{j}c_{ij}x_{ij},
\]

kèm ràng buộc bậc và loại bỏ chu trình con. TSP giả định tập điểm cần thăm là cố định.

Vehicle Routing Problem mở rộng quyết định sang một tập tuyến của nhiều phương tiện. Mỗi khách hàng phải được phục vụ theo yêu cầu; các tuyến thường xuất phát và kết thúc tại depot; các biến thể có thể bổ sung capacity, time window, nhiều depot hoặc pickup–delivery [4], [5]. VRP bao gồm đồng thời quyết định phân khách hàng vào tuyến và quyết định thứ tự phục vụ.

Bài toán luận văn khác cả hai mô hình trên. Tuyến là đường đi mở với hai đầu mút có thể khác nhau; không yêu cầu quay về depot; số phương tiện không phải biến quyết định; tập node trung gian có thể thay đổi thông qua tập ứng viên; và mỗi bản ghi được tối ưu độc lập. TSP/VRP vì vậy được sử dụng làm nền tảng khái niệm và nguồn phương pháp, không phải tên gọi chính thức của mô hình thực nghiệm.

### 2.3.3. Khoảng cách địa lý Haversine

Cho hai điểm có vĩ độ và kinh độ theo radian lần lượt là \((\varphi_1,\lambda_1)\) và \((\varphi_2,\lambda_2)\). Đặt:

\[
\Delta\varphi=\varphi_2-\varphi_1,\qquad
\Delta\lambda=\lambda_2-\lambda_1.
\]

Công thức Haversine được tính như sau:

\[
a=\sin^2\left(\frac{\Delta\varphi}{2}\right)
+\cos(\varphi_1)\cos(\varphi_2)
\sin^2\left(\frac{\Delta\lambda}{2}\right),
\]

\[
c=2\operatorname{atan2}(\sqrt{a},\sqrt{1-a}),
\]

\[
d=R\,c,
\]

trong đó \(R=6.371\) km là bán kính Trái Đất được sử dụng trong mã nguồn. Khoảng cách tuyến bằng tổng Haversine của các cặp node liên tiếp.

Ưu điểm của Haversine là chỉ cần tọa độ, tính nhanh và nhất quán trên toàn dữ liệu. Hạn chế là coi Trái Đất gần hình cầu và đo khoảng cách cung lớn, không phản ánh tuyến đường bộ, sông ngòi, đường cấm, tốc độ, tắc nghẽn hoặc phí đường. Vì vậy, Haversine phù hợp cho giai đoạn so sánh thuật toán nhưng cần được thay bằng ma trận khoảng cách/thời gian đường bộ trước khi hỗ trợ điều phối thực tế.

### 2.3.4. Phương pháp Nearest Neighbor

Nearest Neighbor là heuristic tham lam: từ node hiện tại, chọn node chưa thăm có khoảng cách nhỏ nhất. Biến thể trong luận văn giữ cố định hub đầu và hub cuối, chỉ sắp xếp lại các node trung gian của tuyến lịch sử.

**Mã giả 2.1. Nearest Neighbor với hai đầu mút cố định**

```text
Input: route = [start, intermediate_nodes..., end], coordinates
Output: new_route

current <- start
remaining <- intermediate_nodes
new_route <- [start]

while remaining is not empty:
    next <- node in remaining minimizing distance(current, node)
    append next to new_route
    remove next from remaining
    current <- next

append end to new_route
return new_route
```

Với \(m\) node trung gian và cách cài đặt tìm tuyến tính, số phép so sánh xấp xỉ \(m+(m-1)+\cdots+1\), do đó độ phức tạp thời gian là \(O(m^2)\); bộ nhớ bổ sung là \(O(m)\). Nearest Neighbor nhanh, dễ tái lập và không cần tham số. Tuy nhiên, quyết định tham lam không xét ảnh hưởng dài hạn và không cho phép thay node. Các kết quả kinh điển cũng cho thấy heuristic nearest neighbor không bảo đảm tối ưu cho TSP [34].

### 2.3.5. Tính toán tiến hóa và thuật toán di truyền

Tính toán tiến hóa là một họ phương pháp tối ưu dựa trên quần thể, kế thừa các nguyên lý trừu tượng như biến dị, tái tổ hợp và chọn lọc [35]. Các nhánh thường gặp gồm Genetic Algorithm, Evolution Strategies, Evolutionary Programming và Genetic Programming. Trong phạm vi luận văn, GA là thuật toán được sử dụng để hiện thực hóa quy trình EC.

Một vòng lặp GA tổng quát gồm: khởi tạo quần thể; đánh giá từng cá thể; chọn cha mẹ; lai ghép; đột biến; sửa nghiệm nếu cần; giữ lại một số cá thể tốt; và lặp đến điều kiện dừng. GA không bảo đảm tìm tối ưu toàn cục trong thời gian hữu hạn, nhưng cho phép khám phá nhiều vùng của không gian tổ hợp mà không cần đạo hàm.

#### 2.3.5.1. Biểu diễn nhiễm sắc thể

Với tuyến có \(m\) vị trí trung gian, cá thể được biểu diễn bởi:

\[
\mathbf{x}=(x_1,x_2,\ldots,x_m), \qquad x_i\in C_i.
\]

Mỗi gene chứa mã node được chọn tại vị trí tương ứng. Hai hub đầu–cuối không nằm trong nhiễm sắc thể. Biểu diễn theo vị trí giúp mã hóa trực tiếp điều kiện ứng viên theo vùng, nhưng làm cho phép hoán đổi có thể tạo gene không hợp lệ ở vị trí mới; do đó cần bước repair.

#### 2.3.5.2. Khởi tạo quần thể

Mỗi cá thể ban đầu được tạo bằng cách lấy ngẫu nhiên một node từ từng \(C_i\). Thuật toán ưu tiên node chưa xuất hiện trong cá thể để giảm trùng lặp; khi không còn lựa chọn chưa dùng, vẫn lấy một node hợp lệ từ tập ứng viên. Khởi tạo ngẫu nhiên tạo đa dạng ban đầu, nhưng chưa khai thác tuyến lịch sử hoặc heuristic tốt. Việc seed quần thể bằng nghiệm lịch sử/Nearest Neighbor là một hướng cải tiến hợp lý.

#### 2.3.5.3. Hàm thích nghi

Do bài toán là tối thiểu hóa, cá thể có giá trị \(F(r)\) nhỏ hơn được xem là tốt hơn. Hàm tổng quát gồm:

\[
F(r)=D(r)+\lambda_C P_C(r)+\lambda_T P_T(r).
\]

Khi \(\lambda_C=\lambda_T=0\), thuật toán trở thành GA tối ưu khoảng cách. Khi các hệ số dương, khoảng cách được cân bằng với mức vi phạm proxy. Vì các thành phần khác đơn vị và thang đo, việc hiệu chỉnh \(\lambda\) là cần thiết; giá trị quá nhỏ làm penalty ít ảnh hưởng, còn giá trị quá lớn có thể lấn át khoảng cách.

#### 2.3.5.4. Phép chọn

Tournament selection lấy ngẫu nhiên \(k\) cá thể và chọn cá thể có fitness nhỏ nhất làm cha/mẹ. Phương pháp có chi phí thấp, không cần chuyển fitness thành xác suất dương và điều chỉnh áp lực chọn lọc thông qua \(k\). Nếu \(k\) quá lớn, quần thể có thể hội tụ sớm; nếu quá nhỏ, cải thiện có thể chậm.

#### 2.3.5.5. Lai ghép

Lai ghép theo vị trí lựa chọn gene từ một trong hai cha mẹ với xác suất ngang nhau. Với cha mẹ \(p^{(1)}\) và \(p^{(2)}\), gene con tại vị trí \(i\) nhận một trong hai giá trị \(p_i^{(1)}\) hoặc \(p_i^{(2)}\). Cơ chế này bảo tồn các lựa chọn node tốt ở từng vị trí, nhưng có thể tạo trùng node và không bảo tồn cấu trúc cạnh như các crossover chuyên biệt cho routing. Repair được áp dụng sau lai ghép/đột biến.

#### 2.3.5.6. Đột biến

Thuật toán sử dụng hai dạng đột biến. Đột biến *replace* chọn một vị trí và thay gene bằng node khác trong tập ứng viên của vị trí đó. Đột biến *swap* hoán đổi hai gene, sau đó repair nếu node không thuộc tập ứng viên ở vị trí mới. Replace trực tiếp khám phá lựa chọn node; swap tác động đến thứ tự. Tỷ lệ đột biến kiểm soát sự đánh đổi giữa khai thác và đa dạng.

#### 2.3.5.7. Elitism và repair

Elitism sao chép một số cá thể tốt nhất sang thế hệ kế tiếp, giúp giá trị tốt nhất không bị mất do biến đổi ngẫu nhiên. Repair duyệt nhiễm sắc thể và thay gene nếu gene không thuộc tập ứng viên của vị trí hoặc đã xuất hiện trước đó. Giá trị thay thế được lấy từ tập ứng viên tương ứng. Do thao tác thay thế có yếu tố ngẫu nhiên và có thể không loại bỏ tuyệt đối trùng lặp khi tập ứng viên hạn chế, tính hợp lệ sau repair cần được theo dõi trong thực nghiệm.

#### 2.3.5.8. Điều kiện dừng

Mã nguồn sử dụng số thế hệ cố định. Điều kiện này đơn giản và giúp so sánh cấu hình trong cùng ngân sách. Hạn chế là thuật toán có thể dừng khi còn cải thiện hoặc tiếp tục chạy khi đã hội tụ. Các điều kiện khác có thể gồm số thế hệ không cải thiện, giới hạn thời gian hoặc ngưỡng chất lượng.

### 2.3.6. Tối ưu có ràng buộc bằng penalty

Ràng buộc cứng (*hard constraint*) yêu cầu mọi nghiệm được chấp nhận phải thỏa điều kiện. Ràng buộc mềm (*soft constraint*) cho phép vi phạm nhưng gắn thêm chi phí. Penalty method biến bài toán có ràng buộc thành một hàm mục tiêu tăng cường [36]:

\[
F(x)=f(x)+\sum_{j=1}^{q}\lambda_j P_j(x),
\]

trong đó \(f(x)\) là mục tiêu gốc, \(P_j(x)\ge 0\) đo mức vi phạm và \(\lambda_j\ge 0\) là trọng số.

Trong mã nguồn luận văn, capacity proxy của node \(v\) được ước lượng từ phân vị 95% của lượng đơn lịch sử qua node, nhân hệ số 1,10. Với lượng đơn \(q\) của bản ghi và proxy \(K_v\), mức vượt tương đối là:

\[
p_C(v)=\frac{\max(0,q-K_v)}{K_v}.
\]

Capacity penalty của tuyến là tổng mức vượt trên các node có lookup hợp lệ:

\[
P_C(r)=\sum_{v\in r}p_C(v).
\]

Thời gian ước lượng của tuyến gồm waiting time trung bình tại node và travel time trung bình trên edge. Nếu thiếu travel time của một edge, mã nguồn dùng khoảng cách Haversine nhân với số giây trung vị trên kilômét; nếu thiếu waiting time, dùng trung vị toàn cục. Ngưỡng thời gian của bản ghi bằng 1,10 lần tổng thời gian quan sát của tuyến lịch sử. Time penalty được chuẩn hóa:

\[
P_T(r)=\frac{\max(0,T(r)-T_{limit})}{T_{limit}}.
\]

Cách chuẩn hóa làm cho penalty biểu diễn mức vượt tương đối thay vì đơn vị đơn hàng hoặc giây. Tuy nhiên, việc cộng trực tiếp với khoảng cách vẫn cần hệ số \(\lambda_C\) và \(\lambda_T\). Penalty cố định có ưu điểm đơn giản, ổn định và dễ tái lập; penalty thích nghi có thể phản ứng với tỷ lệ nghiệm khả thi nhưng làm tăng độ phức tạp [15], [24]. Luận văn lựa chọn hệ số cố định sau hiệu chỉnh trên tập mẫu và xem penalty thích nghi là hướng phát triển.

Một giới hạn cần nhấn mạnh là hai penalty không phải ràng buộc vật lý đầy đủ. Capacity penalty không mô phỏng tải đồng thời của tất cả tuyến tại node; time penalty không dùng lịch khởi hành hoặc time window chính thức. Chúng là tín hiệu mềm được xây từ lịch sử để tránh tối ưu khoảng cách một cách tách biệt khỏi dữ liệu vận hành.

## 2.4. Kết luận chương

Chương 2 đã đặt bài toán luận văn trong bối cảnh nghiên cứu tối ưu tuyến, từ các phương pháp chính xác, heuristic, metaheuristic dựa trên quỹ đạo, phương pháp dựa trên quần thể, tính toán tiến hóa đến neural construction. Tổng quan cho thấy bài toán không thiếu các bộ giải VRP tổng quát; yêu cầu riêng nằm ở biểu diễn tuyến có hai đầu mút cố định, lựa chọn node trung gian theo vùng và khả năng xử lý số lượng lớn bản ghi với dữ liệu vận hành không đầy đủ.

Trên cơ sở đó, luận văn lựa chọn một quy trình EC được hiện thực hóa bằng GA, sử dụng Haversine để đo khoảng cách, Historical và Nearest Neighbor làm baseline, cùng capacity/time penalty làm tín hiệu vận hành mềm. Chương tiếp theo sẽ mô tả dữ liệu, phát biểu mô hình chi tiết, quy trình tiền xử lý và cách xây dựng các lookup phục vụ thực nghiệm.

# TÀI LIỆU THAM KHẢO DÙNG CHO CHƯƠNG 1–2

[1] Cục Thương mại điện tử và Kinh tế số, “Thương mại điện tử Việt Nam năm 2024,” Bộ Công Thương, 2024. https://idea.gov.vn/default.aspx?do=detail&id=2ac4b5bc-ddbe-4c25-8ddd-0a40b9dea02e&page=news

[2] Metric, “Thị trường thương mại điện tử Việt Nam năm 2025: Những chuyển dịch đáng chú ý,” 2026. https://metric.vn/insights/thi-truong-tmdt-viet-nam-nam-2025-nhung-chuyen-dich-dang-chu-y/

[3] L. M. Greening, M. Dahan, and A. L. Erera, “Lead-Time-Constrained Middle-Mile Consolidation Network Design with Fixed Origins and Destinations,” *Transportation Research Part B: Methodological*, vol. 174, 102782, 2023. https://doi.org/10.1016/j.trb.2023.102782

[4] G. B. Dantzig and J. H. Ramser, “The Truck Dispatching Problem,” *Management Science*, vol. 6, no. 1, pp. 80–91, 1959. https://doi.org/10.1287/mnsc.6.1.80

[5] G. Laporte, “Fifty Years of Vehicle Routing,” *Transportation Science*, vol. 43, no. 4, pp. 408–416, 2009. https://doi.org/10.1287/trsc.1090.0301

[6] A. W. J. Kolen, A. H. G. Rinnooy Kan, and H. W. J. M. Trienekens, “Vehicle Routing with Time Windows,” *Operations Research*, vol. 35, no. 2, pp. 266–273, 1987. https://doi.org/10.1287/opre.35.2.266

[7] M. Desrochers, J. Desrosiers, and M. Solomon, “A New Optimization Algorithm for the Vehicle Routing Problem with Time Windows,” *Operations Research*, vol. 40, no. 2, pp. 342–354, 1992. https://doi.org/10.1287/opre.40.2.342

[8] R. Baldacci, M. Hadjiconstantinou, and A. Mingozzi, “An Exact Algorithm for the Capacitated Vehicle Routing Problem Based on a Two-Commodity Network Flow Formulation,” *Operations Research*, vol. 52, no. 5, pp. 723–738, 2004. https://doi.org/10.1287/opre.1040.0111

[9] R. Fukasawa et al., “Robust Branch-and-Cut-and-Price for the Capacitated Vehicle Routing Problem,” *Mathematical Programming*, vol. 106, pp. 491–511, 2006. https://doi.org/10.1007/s10107-005-0644-x

[10] G. Clarke and J. W. Wright, “Scheduling of Vehicles from a Central Depot to a Number of Delivery Points,” *Operations Research*, vol. 12, no. 4, pp. 568–581, 1964. https://doi.org/10.1287/opre.12.4.568

[11] M. M. Solomon, “Algorithms for the Vehicle Routing and Scheduling Problems with Time Window Constraints,” *Operations Research*, vol. 35, no. 2, pp. 254–265, 1987. https://doi.org/10.1287/opre.35.2.254

[12] M. W. P. Savelsbergh, “Local Search in Routing Problems with Time Windows,” *Annals of Operations Research*, vol. 4, pp. 285–305, 1985. https://doi.org/10.1007/BF02022044

[13] I. H. Osman, “Metastrategy Simulated Annealing and Tabu Search Algorithms for the Vehicle Routing Problem,” *Annals of Operations Research*, vol. 41, pp. 421–451, 1993. https://doi.org/10.1007/BF02023004

[14] M. Gendreau, A. Hertz, and G. Laporte, “A Tabu Search Heuristic for the Vehicle Routing Problem,” *Management Science*, vol. 40, no. 10, pp. 1276–1290, 1994. https://doi.org/10.1287/mnsc.40.10.1276

[15] J. Xu and J. P. Kelly, “A Network Flow-Based Tabu Search Heuristic for the Vehicle Routing Problem,” *Transportation Science*, vol. 30, no. 4, pp. 379–393, 1996. https://doi.org/10.1287/trsc.30.4.379

[16] É. Taillard, P. Badeau, M. Gendreau, F. Guertin, and J.-Y. Potvin, “A Tabu Search Heuristic for the Vehicle Routing Problem with Soft Time Windows,” *Transportation Science*, vol. 31, no. 2, pp. 170–186, 1997. https://doi.org/10.1287/trsc.31.2.170

[17] O. Bräysy, “A Reactive Variable Neighborhood Search for the Vehicle-Routing Problem with Time Windows,” *INFORMS Journal on Computing*, vol. 15, no. 4, pp. 347–368, 2003. https://doi.org/10.1287/ijoc.15.4.347.24896

[18] S. Ropke and D. Pisinger, “An Adaptive Large Neighborhood Search Heuristic for the Pickup and Delivery Problem with Time Windows,” *Transportation Science*, vol. 40, no. 4, pp. 455–472, 2006. https://doi.org/10.1287/trsc.1050.0135

[19] L. M. Gambardella, É. Taillard, and G. Agazzi, “MACS-VRPTW: A Multiple Ant Colony System for Vehicle Routing Problems with Time Windows,” in *New Ideas in Optimization*, 1999, pp. 63–76.

[20] T. J. Ai and V. Kachitvichyanukul, “Particle Swarm Optimization and Two Solution Representations for Solving the Capacitated Vehicle Routing Problem,” *Computers & Industrial Engineering*, vol. 56, no. 1, pp. 380–387, 2009. https://doi.org/10.1016/j.cie.2008.06.012

[21] C. Prins, “A Simple and Effective Evolutionary Algorithm for the Vehicle Routing Problem,” *Computers & Operations Research*, vol. 31, no. 12, pp. 1985–2002, 2004. https://doi.org/10.1016/S0305-0548(03)00158-8

[22] Y. Nagata, O. Bräysy, and W. Dullaert, “A Penalty-Based Edge Assembly Memetic Algorithm for the Vehicle Routing Problem with Time Windows,” *Computers & Operations Research*, vol. 37, no. 4, pp. 724–737, 2010. https://doi.org/10.1016/j.cor.2009.06.022

[23] T. Vidal, T. G. Crainic, M. Gendreau, N. Lahrichi, and W. Rei, “A Hybrid Genetic Algorithm for Multidepot and Periodic Vehicle Routing Problems,” *Operations Research*, vol. 60, no. 3, pp. 611–624, 2012. https://doi.org/10.1287/opre.1120.1048

[24] T. Vidal, “Hybrid Genetic Search for the CVRP: Open-Source Implementation and SWAP* Neighborhood,” *Computers & Operations Research*, vol. 140, 105643, 2022. https://doi.org/10.1016/j.cor.2021.105643

[25] P. Toth and D. Vigo, “The Granular Tabu Search and Its Application to the Vehicle-Routing Problem,” *INFORMS Journal on Computing*, vol. 15, no. 4, pp. 333–346, 2003. https://doi.org/10.1287/ijoc.15.4.333.24890

[26] L. Accorsi and D. Vigo, “A Fast and Scalable Heuristic for the Solution of Large-Scale Capacitated Vehicle Routing Problems,” *Transportation Science*, vol. 55, no. 4, pp. 832–856, 2021. https://doi.org/10.1287/trsc.2021.1059

[27] L. Accorsi and D. Vigo, “Routing One Million Customers in a Handful of Minutes,” *Computers & Operations Research*, 2024. https://doi.org/10.1016/j.cor.2024.106770

[28] O. Vinyals, M. Fortunato, and N. Jaitly, “Pointer Networks,” in *Advances in Neural Information Processing Systems 28*, 2015. https://papers.nips.cc/paper/5866-pointer-networks

[29] I. Bello et al., “Neural Combinatorial Optimization with Reinforcement Learning,” arXiv:1611.09940, 2016. https://doi.org/10.48550/arXiv.1611.09940

[30] M. Nazari, A. Oroojlooy, L. V. Snyder, and M. Takáč, “Reinforcement Learning for Solving the Vehicle Routing Problem,” in *Advances in Neural Information Processing Systems 31*, 2018. https://papers.nips.cc/paper/8190-reinforcement-learning-for-solving-the-vehicle-routing-problem

[31] W. Kool, H. van Hoof, and M. Welling, “Attention, Learn to Solve Routing Problems!” in *International Conference on Learning Representations*, 2019. https://openreview.net/forum?id=ByxBFsRqYm

[32] Y.-D. Kwon et al., “POMO: Policy Optimization with Multiple Optima for Reinforcement Learning,” in *Advances in Neural Information Processing Systems 33*, 2020. https://proceedings.neurips.cc/paper/2020/hash/f231f2107df69eab0a3862d50018a9b2-Abstract.html

[33] G. Nagy and S. Salhi, “Location-Routing: Issues, Models and Methods,” *European Journal of Operational Research*, vol. 177, no. 2, pp. 649–672, 2007. https://doi.org/10.1016/j.ejor.2006.04.004

[34] D. J. Rosenkrantz, R. E. Stearns, and P. M. Lewis II, “An Analysis of Several Heuristics for the Traveling Salesman Problem,” *SIAM Journal on Computing*, vol. 6, no. 3, pp. 563–581, 1977. https://doi.org/10.1137/0206041

[35] J. H. Holland, *Adaptation in Natural and Artificial Systems*. MIT Press, 1992 (original edition 1975). https://mitpress.mit.edu/9780262581110/adaptation-in-natural-and-artificial-systems/

[36] C. A. Coello Coello, “Theoretical and Numerical Constraint-Handling Techniques Used with Evolutionary Algorithms: A Survey of the State of the Art,” *Computer Methods in Applied Mechanics and Engineering*, vol. 191, no. 11–12, pp. 1245–1287, 2002. https://doi.org/10.1016/S0045-7825(01)00323-1

