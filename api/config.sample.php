<?php
// Copy this file to api/config.php on the hosting and fill in real values.
// Do not publish config.php to GitHub after adding real credentials.

define('DB_HOST', 'localhost');
define('DB_NAME', 'your_database_name');
define('DB_USER', 'your_database_user');
define('DB_PASS', 'your_database_password');

// Admin key used by admin.html. Change this to a long private value.
define('ADMIN_KEY', 'change-this-admin-key');

// Khóa bí mật Ed25519 (128 ký tự hex) sinh Mã kích hoạt Offline cho App Desktop (api/license.php).
// CHỈ đặt trong api/config.php trên hosting, tuyệt đối không đẩy khóa thật lên GitHub.
define('TLHT_OFFLINE_SECRET_KEY_HEX', '');

// Session cookie name for this app.
define('APP_SESSION_NAME', 'giangbai_session');
define('APP_TIMEZONE', 'Asia/Ho_Chi_Minh');

// HuggingFace fallback URL (used when hosting AI/Word processing fails).
define('HF_FALLBACK_URL', 'https://hoangthiencm-giangbai.hf.space');

// Optional Gemini AI support for lesson explanations.
// You can set one key as a string or multiple keys as an array.
define('GEMINI_API_KEYS', []);
define('GEMINI_MODEL', 'gemini-2.5-flash');
define('GEMINI_ENABLED', true);

// Cloudflare Workers AI — nguồn chính cho lộ trình. Keep the secret only in
// api/config.php on the hosting; never expose it through JavaScript or JSON.
define('CLOUDFLARE_AI_WORKER_URL', 'https://late-bird-fe3b.hoangthien-thcstranphu.workers.dev');
define('CLOUDFLARE_AI_WORKER_SECRET', 'paste-the-same-secret-as-APP_SHARED_SECRET');
define('CLOUDFLARE_AI_MODEL', '@cf/qwen/qwen3-30b-a3b-fp8');

// Optional: Cloudflare GraphQL Analytics for tab "Theo dõi AI" in admin.html.
// Create API token with Account Analytics (Read). Account ID is in Cloudflare dashboard URL.
define('CLOUDFLARE_ACCOUNT_ID', '');
define('CLOUDFLARE_API_TOKEN', '');
// Worker script name (subdomain before .workers.dev), e.g. late-bird-fe3b
define('CLOUDFLARE_WORKER_SCRIPT_NAME', 'late-bird-fe3b');

// Telegram bot nhận văn bản. Tạo bot qua @BotFather, giữ token/secret chỉ trên hosting.
// Allowed chats có thể là mảng số hoặc chuỗi ngăn cách bằng dấu phẩy, ví dụ '-1001234567890,123456'.
define('TELEGRAM_VANBAN_BOT_TOKEN', '');
define('TELEGRAM_VANBAN_WEBHOOK_SECRET', 'replace-with-a-long-random-secret');
define('TELEGRAM_VANBAN_ALLOWED_CHATS', []);
define('TELEGRAM_VANBAN_DEFAULT_OWNER_ID', 0);
// URL công khai của trang quản lý văn bản, dùng cho nút “Mở trên Web”.
define('TELEGRAM_VANBAN_WEB_URL', '');

// Optional fallback via ShopAIKey (OpenAI-compatible API).
define('SHOPAIKEY_API_KEY', '');
define('SHOPAIKEY_MODEL', 'deepseek-v4-flash');
define('SHOPAIKEY_ENABLED', true);

// Gửi lịch báo giảng cá nhân qua Gmail SMTP.
// Chỉ đặt APP PASSWORD 16 ký tự trong api/config.php trên hosting; tuyệt đối không đưa vào trình duyệt hoặc Git.
// Bật Xác minh 2 bước cho Gmail trước khi tạo App Password.
define('BAOGIANG_GMAIL_FROM', 'hoangthiencm@gmail.com');
define('BAOGIANG_GMAIL_APP_PASSWORD', '');
// Đặt false để cho phép gửi email trực tiếp tới từng giáo viên trong tổ; đặt true nếu chỉ muốn gửi về email cá nhân người gửi.
define('BAOGIANG_GMAIL_TO_SELF_ONLY', false);

// Google Drive storage (nộp bài, quản lý văn bản, Padlet, lộ trình...).
// Bật Google Drive API trong Google Cloud Console.
//
// CÁCH 1 — Service Account + Shared Drive (khuyến nghị cho trường):
//   1) Tạo Service Account, tải JSON, dán vào GOOGLE_DRIVE_CREDENTIALS_JSON.
//   2) Trong Google Drive: Tạo "Drive dùng chung" (Shared Drive).
//   3) Thêm email Service Account (client_email trong JSON) làm "Quản lý nội dung".
//   4) Tạo thư mục gốc BÊN TRONG Shared Drive (không phải "Drive của tôi").
//   5) Lấy ID thư mục từ URL .../folders/XXXXXXXX → GOOGLE_DRIVE_ROOT_FOLDER_ID.
//   LƯU Ý: Service Account KHÔNG lưu được vào Drive cá nhân dù có chia sẻ thư mục.
//
// CÁCH 2 — OAuth (Drive cá nhân giáo viên):
//   Dùng OAuth Client JSON + GOOGLE_DRIVE_TOKEN_JSON có refresh_token.
define('GOOGLE_DRIVE_CREDENTIALS_JSON', '');
define('GOOGLE_DRIVE_ROOT_FOLDER_ID', '');

// Chỉ cần khi dùng OAuth Client (CÁCH 2). Service Account để trống.
define('GOOGLE_DRIVE_TOKEN_JSON', '');

// Optional DNS fallback for hosting whose resolver intermittently times out.
// This only takes effect when the hosting cURL build supports custom DNS.
define('GOOGLE_DRIVE_DNS_SERVERS', '1.1.1.1,8.8.8.8');

// Optional: pin Google API IPv4 when hosting cannot resolve googleapis.com at all.
// Example lookup: nslookup oauth2.googleapis.com 8.8.8.8
// define('GOOGLE_DRIVE_OAUTH_HOST_IPS', '142.250.191.74');
// define('GOOGLE_DRIVE_API_HOST_IPS', '142.250.191.74');

// Khi hosting không kết nối được Google Drive, quản lý văn bản lưu tệp tạm trong storage/vanban/.
define('VANBAN_LOCAL_STORAGE_FALLBACK', true);
// define('VANBAN_LOCAL_STORAGE_DIR', '/home/user/giangbai/storage/vanban');

// Keep "private" when the root folder is shared with teachers who review files.
// Use "anyone" only if every uploaded file may be opened by anyone with its link.
// Lưu ý: ảnh minh họa trong LESSON_IMAGES luôn được public khi upload (api/lessons.php).
define('GOOGLE_DRIVE_SHARE_MODE', 'private');

// Hard server-side ceiling. Each assignment may choose a lower limit.
define('SUBMISSION_MAX_FILE_MB', 25);

// Maximum combined size the hosting may fetch from Drive to create one ZIP.
// Requires PHP ZipArchive extension on the hosting.
define('SUBMISSION_ZIP_MAX_MB', 500);
