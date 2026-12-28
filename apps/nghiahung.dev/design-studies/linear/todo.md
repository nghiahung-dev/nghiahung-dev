# To-do: Linear → nghiahung.dev

Đọc `design.md` trong thư mục này trước. Trạng thái: việc 1, 2, 3, 4 đã duyệt và làm xong (2026-12-28); việc 5 chưa duyệt

## Kết luận

| Nguyên tắc | Kết luận | Vì sao, với trang này |
| --- | --- | --- |
| 1. Nói một câu rồi dừng | Adapt | Lời chào "Hi, I'm Hung" hợp trang cá nhân nên giữ. Câu bên dưới là danh sách sở thích, chưa nói Hùng làm được gì cho người đọc |
| 2. Phần chính sáng, phần giải thích mờ | Adapt | Thẻ dự án đã có tên đậm và mô tả mờ. Mục "What I do" thì mọi chữ nặng như nhau. Giữ nền giấy ấm, không chuyển sang nền đen |
| 3. Rộng giữa các ý, khít trong một ý | Have | Trên desktop các mục đã cách nhau 96 đến 128px (`--space-7`, `--space-8`), trong mục 8 đến 24px |
| 4. Điểm nhấn dành cho một việc | Adapt | "Talk to me" là việc chính nhưng đang chìm. Màu cam vừa là nét đặc trưng (cái stem) vừa dùng cho gạch đầu dòng nên bị loãng |
| 5. Chuyển động chỉ để trả lời thao tác | Have | Hover 150ms, nhấn 160ms, có reduced-motion. Các commit gần đây cũng đã bỏ bớt hiệu ứng |

## Việc cần làm

- [x] **1. Làm nổi vế chính trong "What I do"**
  - Phục vụ: nguyên tắc 2
  - Ở đâu: `public/index.html`, hai `<li>` trong `.doing`; `public/styles.css`, `.doing li`
  - Thay đổi: bọc "Frontend engineering:" và "I turn your Claude/AI prototype into a real website:" bằng `<strong>`; `.doing li` từ `--color-ink` → `--color-muted`; thêm `.doing strong` dùng `--color-ink`, `font-weight: 550` (độ đậm đã có ở `.contact a`)
  - Kiểm tra: chỉ đọc phần đậm vẫn hiểu Hùng làm gì; chữ mờ đạt ít nhất 4.5:1 ở cả nền sáng và nền tối

- [x] **2. Câu dưới lời chào nói một điều rõ ràng**
  - Phục vụ: nguyên tắc 1
  - Ở đâu: `public/index.html`, `.hero p`
  - Thay đổi: "Frontend Engineer at Employment Hero. I like DX, React, devtools, testing, and running." → "Frontend Engineer at Employment Hero. I also turn Claude/AI prototypes into real websites." (vế sau lấy từ thẻ meta description hiện có)
  - Kiểm tra: đọc riêng phần đầu trang là biết Hùng làm nghề gì và nhận việc gì; tối đa 3 dòng ở 390px
  - Hùng quyết: câu mới bỏ "devtools" và "running". Nếu muốn giữ nét cá nhân này thì bỏ qua việc 2

- [x] **3. Cho "Talk to me" thành nút đặc duy nhất**
  - Phục vụ: nguyên tắc 4
  - Ở đâu: `public/styles.css`, `.bar-cta` và `.bar-cta:hover`
  - Thay đổi: nền trong suốt → `--color-ink`; chữ `--color-ink` → `--color-paper`; viền → `--color-ink`; hover đổi nền sang `color-mix(in oklch, var(--color-ink) 88%, var(--color-paper))`. Giữ nguyên hiệu ứng nhấn
  - Kiểm tra: nheo mắt nhìn phần đầu trang, nút là khối đặc duy nhất; chữ trên nút đạt 4.5:1 ở cả hai chế độ, kể cả khi hover

- [x] **4. Trả màu cam về cho cái stem và các liên kết**
  - Phục vụ: nguyên tắc 4
  - Ở đâu: `public/styles.css`, `.doing li::before`
  - Thay đổi: nền `--color-brand` → `--color-muted`
  - Kiểm tra: trong "What I do", màu cam chỉ còn ở stem cạnh tiêu đề

- [ ] **5. Gọn dòng mô tả trong thẻ dự án**
  - Phục vụ: nguyên tắc 2
  - Ở đâu: `public/index.html`, ba `<li>` trong `.projects`
  - Thay đổi: bỏ "(founder):" ở đầu từng mô tả và viết hoa chữ đầu; thêm một dòng "Founder of all three." trước danh sách, dùng `--color-muted` và `margin-bottom: var(--space-3)`
  - Kiểm tra: vai trò founder vẫn thấy được; mỗi mô tả bắt đầu bằng việc sản phẩm làm

## Ghi chú

- `AGENTS.md` ghi Hùng tự sửa file để học, Claude giải thích; nếu Hùng bảo làm luôn thì Claude làm. Cần hỏi Hùng chọn cách nào khi duyệt.
- `AGENTS.md` cũng ghi "Looks come later". Các việc trên nhỏ, nhưng Hùng quyết có làm lúc này không.
- Push lên `main` là deploy, nên Hùng tự push.
- Ảnh chụp là của Linear, chỉ để tham khảo. Không dùng lại logo, câu chữ, ảnh hay font của họ.
- Ngoài phạm vi: ở footer, liên kết "X" có khoảng trống lạ hai bên do `min-width: var(--tap)`.
- Việc 3: thêm `color` vào `.bar-cta:active`, vì `a:active` sẽ làm chữ trên nút trùng màu nền khi nhấn. Token `--color-accent-soft` không còn ai dùng nên đã xoá.
- Việc 2: Hùng muốn có cả tiếng Anh và tiếng Việt, giọng nhẹ nhàng, nên câu cuối cùng khác câu đề xuất. Mỗi thứ tiếng dài 4 dòng ở 390px, hơn mức 3 dòng đặt ra ban đầu.
