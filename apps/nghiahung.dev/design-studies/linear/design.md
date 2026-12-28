# Nghiên cứu: Linear (trang chủ)

- Nguồn: https://linear.app, xem ngày 2026-12-28
- Spark: "Cảm giác gọn và tự tin của nó" (lời của Hùng)
- Độ tin cậy: đo từ trang thật ở 1440x900 và 390x844
- Chưa biết: menu mobile khi mở, focus bằng bàn phím, light mode (chưa kiểm tra), nhịp chính xác của hiệu ứng hiện headline

## Nói gọn

Trang giới thiệu một phần mềm làm việc nhóm. Nó nói ít, nói thẳng, rồi để sản phẩm tự chứng minh, nên người xem thấy đội này biết rõ mình làm gì.

## Nguyên tắc

### 1. Nói một câu khẳng định rồi dừng

- **Vì sao hiệu quả:** không có câu phụ để giải thích hay rào đón, nên câu chính nghe chắc chắn. Người xem đọc xong trong một nhịp và biết ngay bước tiếp theo.
- **Bằng chứng:** H1 có 8 từ, 2 dòng, 44px/1.00, đậm 590. Ngay dưới là hai nút, không có đoạn mô tả. Chữ không cần to: 44px trên màn 1440, và 24px trên màn 390 (`1440-hero.jpg`, `390-hero.jpg`).
- **Hỏng khi:** câu đó mơ hồ, hoặc bên dưới không có gì chứng minh. Linear có ảnh sản phẩm ngay sau.

### 2. Trong một câu, phần chính sáng và phần giải thích mờ

- **Vì sao hiệu quả:** đọc lướt phần sáng là đủ ý, ai quan tâm thì đọc tiếp phần mờ. Không cần thêm cỡ chữ hay khung, nên trang vẫn gọn.
- **Bằng chứng:** tiêu đề mục 32px/1.25, cả hai vế cùng cỡ và độ đậm 590, chỉ khác màu. Thẻ 18px/1.56: tên đậm 510, mô tả 400, nằm cùng dòng. Chữ sáng tương phản 18.7:1 với nền, chữ mờ 6.1:1 (`1440-section-head.jpg`, `1440-cards.jpg`).
- **Hỏng khi:** phần mờ chứa thông tin bắt buộc phải đọc, hoặc mờ tới mức dưới 4.5:1.

### 3. Khoảng trống rộng giữa các ý, khít trong một ý

- **Vì sao hiệu quả:** mỗi màn hình chỉ có một ý, nên trang không có vẻ tranh giành sự chú ý. Khoảng cách làm việc của đường kẻ và tiêu đề phụ.
- **Bằng chứng:** các mục chính đệm 128px trên và 128px dưới ở 1440, trong khi khoảng cách giữa phần tử nhỏ phổ biến nhất là 4 đến 8px. Đường viền chỉ là nét mảnh 0.5 đến 1px (`1440-section-head.jpg`).
- **Hỏng khi:** nội dung ít, khoảng trống trông như trang chưa làm xong.

### 4. Khung trang trung tính, điểm nhấn để dành cho một việc

- **Vì sao hiệu quả:** khi mọi thứ xung quanh im lặng, thứ duy nhất nổi lên chính là việc nên làm tiếp.
- **Bằng chứng:** trên thanh đầu trang chỉ nút "Sign up" được tô đặc, còn lại là chữ mờ. Ở hero, "Get started" sáng và "Contact sales" chìm. Màu chỉ xuất hiện ở ảnh sản phẩm, nhãn "Beta" và thẻ trích dẫn (`1440-hero.jpg`, `1440-quotes.jpg`).
- **Hỏng khi:** có từ hai điểm nhấn ngang nhau trong cùng một khung nhìn.

### 5. Chuyển động chỉ để trả lời thao tác

- **Vì sao hiệu quả:** phản hồi nhanh và nhỏ làm trang có cảm giác chính xác, không phô diễn.
- **Bằng chứng:** hầu hết transition là 0.1 đến 0.16s, đổi màu hoặc nền. Rê chuột lên thẻ thì vòng tròn mũi tên sáng lên, thẻ đứng yên (`1440-card-hover.png`). Nhấn nút thì co còn 0.97 (đọc từ CSS).
- **Hỏng khi:** thao tác làm thay đổi bố cục lớn, lúc đó cần chuyển động để người xem không bị lạc.

## Dữ kiện

| Khía cạnh | Trang này làm gì |
| --- | --- |
| Bố cục | Canh trái theo một lề chung, khối rộng 1344px; thẻ chia 2 hoặc 3 cột, chung viền. Chỉ phần kết là canh giữa |
| Chữ | Inter Variable; Berkeley Mono cho nhãn và mã. 44 (H1), 32 (tiêu đề mục), 18 và 15 (nội dung), 13 (menu). To nhất là câu kết 72px |
| Màu | Nền `rgb(8,9,10)`; chữ chính `rgb(247,248,248)`; chữ phụ `rgb(138,143,152)`. Màu mạnh chỉ ở ảnh sản phẩm, nhãn và trích dẫn |
| Khoảng cách | Mục chính đệm 128px trên và dưới; bên trong chủ yếu 4 đến 8px |
| Hình khối, chiều sâu | Nút bo tròn hẳn; góc nhỏ phổ biến 6 đến 8px; viền 0.5 đến 1px, bóng rất nhẹ |
| Chuyển động | Hover đổi màu/nền 0.1 đến 0.16s, phần lớn `cubic-bezier(0.25,0.46,0.45,0.94)`; headline hiện dần khi vào trang; có xử lý reduced-motion |
| Mobile | H1 còn 24px, tiêu đề mục 20px; menu gom vào nút hai gạch, vẫn giữ "Sign up"; thẻ xếp dọc; trích dẫn thành hàng tràn mép phải |
| Hình ảnh | Giao diện sản phẩm dựng lại, mờ dần ở mép; người chỉ có ở avatar nhỏ |
| Giọng văn | Câu ngắn, động từ mạnh, không có dấu chấm than |

## Bỏ lại

- Chữ `rgb(98,102,109)` trên nền tối chỉ đạt 3.45:1, dưới mức 4.5:1 cho chữ nhỏ.
- Headline chờ hiệu ứng mới hiện. Trong trình duyệt chạy ẩn, nó vẫn trống sau 3 đến 4 giây; với người dùng thường thì chưa đo.
- Chữ trong ảnh sản phẩm trên mobile chỉ 8 đến 10px, gần như không đọc được.
- Trang dài khoảng 8.800px ở 1440. Trang cá nhân không cần nhiều như vậy.
