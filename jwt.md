# Kế hoạch: JWT Auth + RBAC (users trong Postgres)

## Mục tiêu

- Cho phép người dùng không đăng nhập vẫn quét QR (public).
- Người dùng đăng nhập bằng tài khoản trong DB nhận JWT.
- Phân quyền theo role (reader/editor/admin) để CRUD dữ liệu.

## Thay đổi cơ sở dữ liệu (Postgres)

- Tạo bảng và quan hệ:
- `auth.users(id, email UNIQUE, password_hash, is_active, created_at)`
- `auth.roles(id, name UNIQUE)` với giá trị mẫu: `reader`, `editor`, `admin`.
- `auth.user_roles(user_id, role_id)`.
- Index: `users.email`, `user_roles(user_id)`, `user_roles(role_id)`.
- Seed: 1 admin mặc định; thêm vai trò.
- Lưu ý: tiếp tục dùng view `agri.v_qr_public` (public) và `agri.v_qr_lookup` (chi tiết) cho API.

## Backend Node.js

- Env (.env): `JWT_SECRET`, `JWT_EXPIRES=1h` (ví dụ).
- Thêm thư viện: `bcrypt`, `jsonwebtoken`.
- Route mới:
- `POST /api/auth/login` (email, password) → trả `accessToken`.
- `GET /api/auth/me` (Bearer) → trả thông tin user + roles.
- Middleware:
- `authenticateJWT` đọc `Authorization: Bearer <token>` → gắn `req.user`.
- `authorizeRoles(...allowed)` kiểm tra giao cắt role.
- Controller Auth:
- Đọc user theo email, so sánh `bcrypt.compare`, tạo JWT (payload: `sub`, `email`, `roles`).
- Áp quyền cho CRUD routes (ví dụ):
- Reader: chỉ GET.
- Editor: thêm/sửa (PUT/POST).
- Admin: xóa (DELETE) + tác vụ nhạy cảm.
- Giữ endpoint công khai (không cần token):
- `GET /api/products/:code` (đọc từ `agri.v_qr_public` hoặc `v_qr_lookup` theo nhu cầu UI).

## Frontend (public/app.js)

- Thêm form đăng nhập (email/password) → gọi `POST /api/auth/login`.
- Lưu `accessToken` (localStorage) và gắn vào header khi gọi các endpoint cần bảo vệ.
- Hiển thị/ẩn các nút CRUD theo role đọc từ `/api/auth/me`.

## Bảo mật

- Hash mật khẩu với `bcrypt` (salt rounds 10-12).
- JWT ký bằng `HS256`, secret đủ mạnh, không commit `.env`.
- CORS đã bật. Xem xét `SameSite` nếu sau này dùng cookie.

## SQL đề xuất (rút gọn, đưa vào `MangoDB/Security.sql` hoặc file mới `Auth.sql`)

- Tạo schema `auth` (nếu chưa có).
- Tạo bảng `users`, `roles`, `user_roles` và seed dữ liệu.

## Tích hợp tối thiểu vào mã hiện tại

- Thêm folder: `src/middleware/auth.js`, `src/controllers/authController.js`, cập nhật `src/routes/productRoutes.js` nếu có CRUD.
- Không thay đổi luồng quét QR công khai.