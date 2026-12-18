<?php
require_once __DIR__ . '/db.php';

function json_body(): array
{
    $raw = file_get_contents('php://input');
    if (!$raw) return [];
    $data = json_decode($raw, true);
    return is_array($data) ? $data : [];
}

function respond(array $payload, int $status = 200): void
{
    http_response_code($status);
    header('Content-Type: application/json; charset=utf-8');
    echo json_encode($payload, JSON_UNESCAPED_UNICODE);
    exit;
}

function require_admin_key(): void
{
    $key = $_SERVER['HTTP_X_ADMIN_KEY'] ?? ($_GET['admin_key'] ?? '');
    if (!defined('ADMIN_KEY') || !hash_equals(ADMIN_KEY, $key)) {
        respond(['error' => 'Sai Admin Key hoặc không có quyền quản trị.'], 401);
    }
}

function page_catalog(): array
{
    return [
        'lotrinhtoan4' => ['title' => 'Lộ trình tự học Toán 4', 'url' => 'lotrinhtoan4.html'],
        'lotrinhtoan5' => ['title' => 'Lộ trình tự học Toán 5', 'url' => 'lotrinhtoan5.html'],
        'lotrinhtoan6' => ['title' => 'Lộ trình tự học Toán 6', 'url' => 'lotrinhtoan6.html'],
        'lotrinhtoan7' => ['title' => 'Lộ trình tự học Toán 7', 'url' => 'lotrinhtoan7.html'],
        'lotrinhtoan8' => ['title' => 'Lộ trình tự học Toán 8', 'url' => 'lotrinhtoan8.html'],
        'lotrinhtoan9' => ['title' => 'Lộ trình tự học Toán 9', 'url' => 'lotrinhtoan9.html'],
        'gslides' => ['title' => 'Trình chiếu Slides', 'url' => 'gslides.html'],
        'vehinh' => ['title' => 'Vẽ hình học AI', 'url' => 'vehinh.html'],
        'sualoichinhta' => ['title' => 'Sửa lỗi chính tả AI', 'url' => 'sualoichinhta.html'],
        'wordtotex' => ['title' => 'Word → LaTeX (ex_test) & PDF', 'url' => 'wordtotex.html'],
        'smartquiz' => ['title' => 'Soạn câu hỏi/Game AI', 'url' => 'smartquiz.html'],
        'matrande' => ['title' => 'Đề từ ma trận', 'url' => 'matrande.html'],
        'soankhbd' => ['title' => 'Soạn Kế hoạch Bài dạy AI (KHBD)', 'url' => 'soankhbd.html'],
        'taovideo' => ['title' => 'Tạo video bài giảng', 'url' => 'taovideo/index.html'],
        'tronde' => ['title' => 'Trộn đề thi', 'url' => 'tronde.html'],
        'thitructuyen' => ['title' => 'Thi Online', 'url' => 'thitructuyen.html'],
        'kttx' => ['title' => 'Đề kiểm tra thường xuyên', 'url' => 'kttx.html'],
        'sodiem' => ['title' => 'Sổ điểm & KTTX', 'url' => 'sodiem.html'],
        'nopbai' => ['title' => 'Giao & nhận bài', 'url' => 'nopbai-quanly.html'],
        'padlet' => ['title' => 'Bảng chia sẻ Padlet', 'url' => 'padlet_ht.html'],
        'vietbaocao' => ['title' => 'Viết báo cáo AI', 'url' => 'vietbaocao.html'],
        'taobaitap' => ['title' => 'Tạo bài tập', 'url' => 'https://gemini.google.com/app/60fb4374a4209a92?hl=vi'],
        'rutgon' => ['title' => 'Link rút gọn & QR', 'url' => 'rutgon.html'],
        'thongketientrinh' => ['title' => 'Thống kê tiến trình lớp', 'url' => 'thongketientrinh.html'],
        'quanlyvanban' => ['title' => 'Quản lý văn bản', 'url' => 'quanlyvanban.html'],
        'theodoiai' => ['title' => 'Theo dõi AI lộ trình', 'url' => 'theodoi-ai.html'],
        'thanhtich' => ['title' => 'Thống kê thành tích', 'url' => 'thanhtich.html'],
        'nhomgemini' => ['title' => 'Quản lý Nhóm Gemini Family', 'url' => 'nhomgemini.html'],
        'thoikhoabieu' => ['title' => 'Xếp thời khóa biểu', 'url' => 'thoikhoabieu.html'],
        'phancongtochuyenmon' => ['title' => 'Quản lý tổ chuyên môn', 'url' => 'phancongtochuyenmon.html'],
        'xaydungphuluc' => ['title' => 'Xây dựng Phụ lục 1, 2, 3 (CV 5512 - THCS)', 'url' => 'xaydungphuluc.html'], 'duyetgiaoan' => ['title' => 'Duyệt Giáo Án AI', 'url' => 'duyetgiaoan.html'], 'duyetde' => ['title' => 'Rà soát & Hiệu chỉnh Đề Kiểm Tra (Duyệt đề AI)', 'url' => 'duyetde.html'], 'nghiencuubaihoc' => ['title' => 'Nghiên cứu bài học AI', 'url' => 'nghiencuubaihoc.html'],
        'canvas_soankhbd' => ['title' => 'CANVAS_SOANKHBD', 'url' => 'https://gemini.google.com/app/74fb6bf46c11076a?hl=vi'],
        'canvas_soanlotrinh' => ['title' => 'CANVAS_SOẠN LỘ TRÌNH', 'url' => 'https://gemini.google.com/app/0fdb1756f609d61f?hl=vi'],
        'canvas_sangkien' => ['title' => 'CANVAS_SÁNG KIẾN', 'url' => 'https://gemini.google.com/app/e6bf41201af60de3?hl=vi'],
    ];
}

function teacher_workspace_page_ids(): array
{
    return [
        'thongketientrinh',
        'quanlyvanban',
        'thanhtich',
        'nhomgemini',
        'theodoiai',
        'gslides',
        'vehinh',
        'sualoichinhta',
        'wordtotex',
        'smartquiz',
        'matrande',
        'soankhbd',
        'taovideo',
        'tronde',
        'thitructuyen',
        'kttx',
        'sodiem',
        'nopbai',
        'padlet',
        'vietbaocao',
        'taobaitap',
        'thoikhoabieu',
        'phancongtochuyenmon',
        'rutgon',
        'xaydungphuluc', 'duyetgiaoan', 'duyetde', 'nghiencuubaihoc',
        'canvas_soankhbd', 'canvas_soanlotrinh', 'canvas_sangkien',
    ];
}

function teacher_default_workspace_extras(): array
{
    return ['thongketientrinh', 'thanhtich', 'thoikhoabieu', 'phancongtochuyenmon', 'xaydungphuluc', 'duyetgiaoan', 'duyetde'];
}

function teacher_all_page_ids(): array
{
    return array_values(array_unique(array_merge(
        array_keys(lotrinh_page_subjects()),
        teacher_workspace_page_ids()
    )));
}

function teacher_feature_keys_for_pages(): array
{
    return [
        'gslides' => 'gslides',
        'vehinh' => 'vehinh',
        'sualoichinhta' => 'sualoichinhta',
        'wordtotex' => 'wordtotex',
        'smartquiz' => 'smartquiz',
        'matrande' => 'matrande',
        'soankhbd' => 'soankhbd',
        'taovideo' => 'taovideo',
        'tronde' => 'tronde',
        'thitructuyen' => 'thitructuyen',
        'kttx' => 'kttx',
        'sodiem' => 'sodiem',
        'nopbai' => 'nopbai',
        'padlet' => 'padlet',
        'vietbaocao' => 'vietbaocao',
        'taobaitap' => 'taobaitap',
        'thoikhoabieu' => 'thoikhoabieu',
        'phancongtochuyenmon' => 'phancongtochuyenmon',
        'rutgon' => 'rutgon',
        'thanhtich' => 'thanhtich',
        'nhomgemini' => 'nhomgemini',
        'xaydungphuluc' => 'xaydungphuluc', 'duyetgiaoan' => 'duyetgiaoan', 'duyetde' => 'duyetde', 'nghiencuubaihoc' => 'nghiencuubaihoc',
        'canvas_soankhbd' => 'canvas_soankhbd',
        'canvas_soanlotrinh' => 'canvas_soanlotrinh',
        'canvas_sangkien' => 'canvas_sangkien',
    ];
}

function teacher_tool_pages_from_user_features(string $username): array
{
    $username = trim($username);
    if ($username === '') {
        return [];
    }

    $path = dirname(__DIR__) . DIRECTORY_SEPARATOR . 'global_config.json';
    if (!is_file($path)) {
        return [];
    }

    $cfg = json_decode((string)file_get_contents($path), true);
    if (!is_array($cfg)) {
        return [];
    }

    $userFeat = $cfg['user_features'][$username] ?? null;
    if (!is_array($userFeat)) {
        return [];
    }

    $pages = [];
    foreach (teacher_feature_keys_for_pages() as $feature => $pageId) {
        if (!empty($userFeat[$feature])) {
            $pages[] = $pageId;
        }
    }

    return $pages;
}

function teacher_allowed_pages_resolved(array $user): array
{
    $raw = json_decode($user['allowed_pages_json'] ?? '[]', true);
    // allowed_pages_json is the sole source of per-teacher permissions.
    $allowEmpty = ($user['role'] ?? '') === 'teacher';
    return normalize_pages(is_array($raw) ? $raw : [], $allowEmpty);
}

function normalize_pages($pages, bool $allowEmpty = true): array
{
    $catalog = page_catalog();
    $aliases = ['lotrinh' => 'lotrinhtoan6'];
    if (!is_array($pages)) return $allowEmpty ? [] : ['lotrinhtoan6'];
    $clean = [];
    foreach ($pages as $page) {
        $page = $aliases[$page] ?? $page;
        if (isset($catalog[$page])) $clean[] = $page;
    }
    $unique = array_values(array_unique($clean));
    return ($unique || $allowEmpty) ? $unique : ['lotrinhtoan6'];
}

function lotrinh_page_subjects(): array
{
    return [
        'lotrinhtoan4' => 'Toán 4',
        'lotrinhtoan5' => 'Toán 5',
        'lotrinhtoan6' => 'Toán 6',
        'lotrinhtoan7' => 'Toán 7',
        'lotrinhtoan8' => 'Toán 8',
        'lotrinhtoan9' => 'Toán 9',
    ];
}

function subject_for_lotrinh_page(string $page): ?string
{
    return lotrinh_page_subjects()[$page] ?? null;
}

function lotrinh_page_for_subject(string $subject): ?string
{
    $page = array_search(trim($subject), lotrinh_page_subjects(), true);
    return $page === false ? null : (string)$page;
}

function ensure_student_notifications_schema(PDO $pdo): void
{
    $pdo->exec("CREATE TABLE IF NOT EXISTS student_notifications (
        id BIGINT AUTO_INCREMENT PRIMARY KEY,
        student_id INT NOT NULL,
        event_key VARCHAR(160) NOT NULL,
        notification_type ENUM('lesson', 'exam') NOT NULL,
        entity_id VARCHAR(40) NOT NULL,
        subject VARCHAR(80) NOT NULL DEFAULT '',
        title VARCHAR(255) NOT NULL,
        message TEXT DEFAULT NULL,
        created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
        read_at DATETIME DEFAULT NULL,
        UNIQUE KEY uniq_student_notification (student_id, event_key),
        INDEX idx_student_notifications_unread (student_id, read_at, created_at)
    ) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci");
}

function create_student_notification(PDO $pdo, int $studentId, string $eventKey, string $type, string $entityId, string $subject, string $title, string $message): void
{
    if ($studentId <= 0) return;
    ensure_student_notifications_schema($pdo);
    $stmt = $pdo->prepare('INSERT IGNORE INTO student_notifications (student_id, event_key, notification_type, entity_id, subject, title, message) VALUES (?, ?, ?, ?, ?, ?, ?)');
    $stmt->execute([$studentId, $eventKey, $type, $entityId, trim($subject), trim($title), trim($message)]);
}

function notify_students_for_lesson(PDO $pdo, int $lessonId, string $subject, string $title): void
{
    ensure_student_notifications_schema($pdo);
    $students = $pdo->query("SELECT id, allowed_pages_json FROM users WHERE role = 'student' AND is_active = 1")->fetchAll();
    $eventKey = 'lesson:' . $lessonId;
    foreach ($students as $student) {
        $pages = json_decode((string)($student['allowed_pages_json'] ?? '[]'), true);
        if (!in_array($subject, subjects_for_allowed_pages(is_array($pages) ? $pages : []), true)) continue;
        create_student_notification(
            $pdo,
            (int)$student['id'],
            $eventKey,
            'lesson',
            (string)$lessonId,
            $subject,
            'Bài học mới: ' . $title,
            'Giáo viên vừa mở một bài học mới. Em vào học nhé.'
        );
    }
}

function remove_entity_notifications(PDO $pdo, string $type, string $entityId): void
{
    ensure_student_notifications_schema($pdo);
    $pdo->prepare('DELETE FROM student_notifications WHERE notification_type = ? AND entity_id = ?')->execute([$type, $entityId]);
}

function lotrinh_route_order(): array
{
    return ['lotrinhtoan4', 'lotrinhtoan5', 'lotrinhtoan6', 'lotrinhtoan7', 'lotrinhtoan8', 'lotrinhtoan9'];
}

function ensure_teacher_lotrinh_scope(array $pages): array
{
    // Do not expand teacher scope: preserve exactly the pages selected by Admin.
    return normalize_pages($pages, true);
}

function maybe_upgrade_teacher_allowed_pages(PDO $pdo, array $user): array
{
    if (($user['role'] ?? '') !== 'teacher') {
        return $user;
    }

    $current = normalize_pages(json_decode($user['allowed_pages_json'] ?? '[]', true), true);
    $upgraded = ensure_teacher_lotrinh_scope($current);

    if ($upgraded === $current) {
        return $user;
    }

    $json = json_encode($upgraded, JSON_UNESCAPED_UNICODE);
    $pdo->prepare('UPDATE users SET allowed_pages_json = ? WHERE id = ?')
        ->execute([$json, (int)$user['id']]);
    $user['allowed_pages_json'] = $json;

    return $user;
}

function subjects_for_allowed_pages($pages): array
{
    $pages = normalize_pages(is_array($pages) ? $pages : []);
    $subjects = [];
    foreach ($pages as $page) {
        $subject = subject_for_lotrinh_page($page);
        if ($subject) {
            $subjects[] = $subject;
        }
    }
    return array_values(array_unique($subjects));
}

function infer_subject_from_class_name(string $className): ?string
{
    $name = trim($className);
    if ($name === '') {
        return null;
    }

    $subjects = array_values(lotrinh_page_subjects());
    usort($subjects, static fn(string $a, string $b): int => strlen($b) <=> strlen($a));
    foreach ($subjects as $subject) {
        if (mb_stripos($name, $subject) !== false) {
            return $subject;
        }
    }

    if (preg_match('/\b([4-9])[A-Za-z]{0,3}\b/u', $name, $matches)) {
        return 'Toán ' . $matches[1];
    }

    return null;
}

function class_subject_map_from_students(array $students): array
{
    $counts = [];
    foreach ($students as $student) {
        $class = trim((string)($student['class_name'] ?? ''));
        if ($class === '') {
            continue;
        }
        $pages = json_decode((string)($student['allowed_pages_json'] ?? '[]'), true);
        foreach (subjects_for_allowed_pages(is_array($pages) ? $pages : []) as $subject) {
            $counts[$class][$subject] = ($counts[$class][$subject] ?? 0) + 1;
        }
    }

    $map = [];
    foreach ($counts as $class => $subjectCounts) {
        if (!$subjectCounts) {
            continue;
        }
        arsort($subjectCounts);
        $map[$class] = (string) array_key_first($subjectCounts);
    }

    foreach ($students as $student) {
        $class = trim((string)($student['class_name'] ?? ''));
        if ($class === '' || isset($map[$class])) {
            continue;
        }
        $inferred = infer_subject_from_class_name($class);
        if ($inferred) {
            $map[$class] = $inferred;
        }
    }

    return $map;
}

function primary_lotrinh_page($pages): ?string
{
    $pages = normalize_pages(is_array($pages) ? $pages : []);
    foreach (lotrinh_route_order() as $page) {
        if (in_array($page, $pages, true)) {
            return $page;
        }
    }
    return null;
}

function normalize_teacher_class_name(string $raw): string
{
    $parts = preg_split('/[,;|]+/', trim($raw)) ?: [];
    $classes = [];
    foreach ($parts as $part) {
        $className = trim((string)$part);
        if ($className !== '') {
            $classes[] = $className;
        }
    }

    return implode(', ', array_values(array_unique($classes)));
}

function teacher_managed_classes(array $user): array
{
    if (($user['role'] ?? '') !== 'teacher') {
        return [];
    }

    $raw = trim((string)($user['class_name'] ?? ''));
    if ($raw === '') {
        return [];
    }

    $parts = preg_split('/[,;|]+/', $raw) ?: [];
    $classes = [];
    foreach ($parts as $part) {
        $className = trim((string)$part);
        if ($className !== '') {
            $classes[] = $className;
        }
    }

    return array_values(array_unique($classes));
}

function teacher_can_view_student_class(array $user, string $studentClass): bool
{
    $managedClasses = teacher_managed_classes($user);
    if (!$managedClasses) {
        return false;
    }

    $studentClass = trim($studentClass);
    if ($studentClass === '') {
        return false;
    }

    return in_array($studentClass, $managedClasses, true);
}

function teacher_allowed_subjects(array $user): array
{
    if (($user['role'] ?? '') !== 'teacher') {
        return [];
    }

    $pages = normalize_pages(json_decode($user['allowed_pages_json'] ?? '[]', true));
    $subjects = [];
    foreach ($pages as $page) {
        $subject = subject_for_lotrinh_page($page);
        if ($subject) {
            $subjects[] = $subject;
        }
    }

    return array_values(array_unique($subjects));
}

function teacher_can_manage_subject(?array $user, string $subject, bool $isAdmin = false): bool
{
    if ($isAdmin) {
        return true;
    }
    if (!$user || ($user['role'] ?? '') !== 'teacher') {
        return false;
    }

    $subject = trim($subject);
    if ($subject === '') {
        return false;
    }

    return in_array($subject, teacher_allowed_subjects($user), true);
}

function require_lesson_manager(bool $isAdmin, ?array $sessionUser, ?string $subject = null): void
{
    if (!$isAdmin && !$sessionUser) {
        respond(['error' => 'Chưa đăng nhập. Vui lòng đăng nhập lại qua trang Đăng nhập.'], 401);
    }

    $canManageLessons = $isAdmin || (($sessionUser['role'] ?? '') === 'teacher');
    if (!$canManageLessons) {
        respond(['error' => 'Tài khoản không có quyền soạn bài học.'], 403);
    }

    if ($subject !== null && !$isAdmin && !teacher_can_manage_subject($sessionUser, $subject, false)) {
        respond(['error' => 'Tài khoản không có quyền soạn bài học cho lộ trình này.'], 403);
    }
}

function account_duration_options(): array
{
    return [
        'forever' => 'Không giới hạn',
        '1_month' => '1 tháng',
        '3_months' => '3 tháng',
        '9_months' => '9 tháng',
        '1_year' => '1 năm',
    ];
}

function normalize_duration_option(?string $option): string
{
    $option = trim((string)$option);
    $options = account_duration_options();
    return array_key_exists($option, $options) ? $option : 'forever';
}

function resolve_account_expiry(?string $option, ?string $previousOption = null, ?string $currentExpiresAt = null): array
{
    $option = normalize_duration_option($option);
    if ($option === 'forever') {
        return ['expires_option' => 'forever', 'expires_at' => null];
    }

    if ($option === normalize_duration_option($previousOption) && !empty($currentExpiresAt)) {
        return ['expires_option' => $option, 'expires_at' => $currentExpiresAt];
    }

    $date = new DateTime('now');
    if ($option === '1_month') {
        $date->modify('+1 month');
    } elseif ($option === '3_months') {
        $date->modify('+3 months');
    } elseif ($option === '9_months') {
        $date->modify('+9 months');
    } elseif ($option === '1_year') {
        $date->modify('+1 year');
    }

    return ['expires_option' => $option, 'expires_at' => $date->format('Y-m-d H:i:s')];
}

function ensure_users_expires_option_column(PDO $pdo): void
{
    try {
        $stmt = $pdo->query("SHOW COLUMNS FROM users LIKE 'expires_option'");
        if (!$stmt->fetch()) {
            $pdo->exec("ALTER TABLE users ADD COLUMN expires_option VARCHAR(20) NOT NULL DEFAULT 'forever' AFTER expires_at");
        }
    } catch (Throwable $e) {
        // Column migration is best-effort for older databases.
    }
}

function ensure_users_registration_status_column(PDO $pdo): void
{
    try {
        $stmt = $pdo->query("SHOW COLUMNS FROM users LIKE 'registration_status'");
        if (!$stmt->fetch()) {
            $pdo->exec("ALTER TABLE users ADD COLUMN registration_status VARCHAR(20) NOT NULL DEFAULT 'approved' AFTER is_active");
        }
    } catch (Throwable $e) {
        // Column migration is best-effort for older databases.
    }
}

function user_api_key_secret(): string
{
    $raw = '';
    if (defined('API_KEY_ENCRYPTION_SECRET') && is_string(API_KEY_ENCRYPTION_SECRET) && API_KEY_ENCRYPTION_SECRET !== '') {
        $raw = API_KEY_ENCRYPTION_SECRET;
    } elseif (defined('ADMIN_KEY') && is_string(ADMIN_KEY) && ADMIN_KEY !== '') {
        $raw = ADMIN_KEY . '|giangbai-user-api-keys';
    } else {
        $raw = 'giangbai-user-api-keys-fallback';
    }
    return hash('sha256', $raw, true);
}

function is_encrypted_user_api_key(string $value): bool
{
    return strncmp($value, 'enc:v1:', 7) === 0;
}

function encrypt_user_api_key($rawKey): string
{
    $plain = trim((string)$rawKey);
    if ($plain === '') {
        return '';
    }
    if (is_encrypted_user_api_key($plain)) {
        return $plain;
    }
    $iv = random_bytes(16);
    $cipher = openssl_encrypt($plain, 'AES-256-CBC', user_api_key_secret(), OPENSSL_RAW_DATA, $iv);
    if ($cipher === false) {
        return '';
    }
    return 'enc:v1:' . base64_encode($iv . $cipher);
}

function decrypt_user_api_key($encryptedKey): string
{
    $value = trim((string)$encryptedKey);
    if ($value === '') {
        return '';
    }
    if (!is_encrypted_user_api_key($value)) {
        return $value;
    }
    $raw = base64_decode(substr($value, 7), true);
    if (!is_string($raw) || strlen($raw) < 17) {
        return '';
    }
    $plain = openssl_decrypt(substr($raw, 16), 'AES-256-CBC', user_api_key_secret(), OPENSSL_RAW_DATA, substr($raw, 0, 16));
    return is_string($plain) ? $plain : '';
}

function mask_user_api_key(string $rawKey): string
{
    $key = trim($rawKey);
    if ($key === '') {
        return '';
    }
    $keep = min(7, max(0, strlen($key) - 4));
    return substr($key, 0, $keep) . '...****';
}

function stored_api_keys_items($raw): array
{
    $updatedAt = '';
    $encrypted = false;
    if (is_string($raw) && trim($raw) !== '') {
        $decoded = json_decode($raw, true);
        if (is_array($decoded)) {
            $raw = $decoded;
        } else {
            $raw = preg_split('/[\r\n,;]+/', $raw) ?: [];
        }
    }
    if (is_array($raw) && isset($raw['keys']) && is_array($raw['keys']) && (isset($raw['v']) || isset($raw['alg']))) {
        $updatedAt = trim((string)($raw['updated_at'] ?? ''));
        $encrypted = (($raw['alg'] ?? '') === 'AES-256-CBC') || !empty($raw['v']);
        $raw = $raw['keys'];
    }
    if (!is_array($raw)) {
        return ['items' => [], 'updated_at' => $updatedAt, 'encrypted' => $encrypted];
    }
    $items = [];
    foreach ($raw as $item) {
        if (is_array($item) || is_object($item)) {
            continue;
        }
        $value = trim((string)$item);
        if ($value === '') {
            continue;
        }
        if (is_encrypted_user_api_key($value)) {
            $encrypted = true;
        }
        $items[] = $value;
    }
    return ['items' => $items, 'updated_at' => $updatedAt, 'encrypted' => $encrypted];
}

function parse_stored_api_keys($raw): array
{
    $bundle = stored_api_keys_items($raw);
    $keys = [];
    foreach ($bundle['items'] as $item) {
        $k = trim(decrypt_user_api_key($item));
        if (strlen($k) > 10 && !in_array($k, $keys, true)) {
            $keys[] = $k;
        }
    }
    return $keys;
}

function stored_api_keys_need_encryption($raw): bool
{
    $bundle = stored_api_keys_items($raw);
    if (!$bundle['items']) {
        return false;
    }
    foreach ($bundle['items'] as $item) {
        if (!is_encrypted_user_api_key($item)) {
            return true;
        }
    }
    return empty($bundle['encrypted']);
}

function encode_stored_api_keys(array $plainKeys): string
{
    $encrypted = [];
    foreach ($plainKeys as $key) {
        $blob = encrypt_user_api_key($key);
        if ($blob !== '') {
            $encrypted[] = $blob;
        }
    }
    return json_encode([
        'v' => 1,
        'alg' => 'AES-256-CBC',
        'updated_at' => date('c'),
        'keys' => array_values($encrypted),
    ], JSON_UNESCAPED_UNICODE);
}

function collect_api_keys_from_input($rawInput): array
{
    $inputItems = [];
    if (is_array($rawInput)) {
        $inputItems = $rawInput;
    } elseif (is_string($rawInput)) {
        $inputItems = preg_split('/[\r\n,;]+/', $rawInput) ?: [];
    }
    return parse_stored_api_keys($inputItems);
}

function looks_like_masked_api_key(string $key): bool
{
    return str_contains($key, '...****') || str_ends_with($key, '****');
}

function filter_posted_api_keys(array $keys): array
{
    $clean = [];
    foreach ($keys as $key) {
        $value = trim((string)$key);
        if ($value === '' || looks_like_masked_api_key($value) || is_encrypted_user_api_key($value)) {
            continue;
        }
        if (strlen($value) > 10 && !in_array($value, $clean, true)) {
            $clean[] = $value;
        }
    }
    return $clean;
}

function save_user_key_column(PDO $pdo, int $userId, string $column, array $keys): void
{
    if ($column !== 'gemini_keys' && $column !== 'mistral_keys') {
        respond(['error' => 'Cột key không hợp lệ.'], 400);
    }
    if (empty($keys)) {
        $stmt = $pdo->prepare("UPDATE users SET {$column} = NULL WHERE id = ?");
        $stmt->execute([$userId]);
        return;
    }
    $stmt = $pdo->prepare("UPDATE users SET {$column} = ? WHERE id = ?");
    $stmt->execute([encode_stored_api_keys($keys), $userId]);
}

function ensure_users_gemini_keys_column(PDO $pdo): void
{
    try {
        $stmt = $pdo->query("SHOW COLUMNS FROM users LIKE 'gemini_keys'");
        if (!$stmt->fetch()) {
            $pdo->exec("ALTER TABLE users ADD COLUMN gemini_keys TEXT NULL DEFAULT NULL AFTER allowed_pages_json");
        }
    } catch (Throwable $e) {
        // Column migration is best-effort for older databases.
    }
}

function ensure_users_ai_key_columns(PDO $pdo): void
{
    ensure_users_gemini_keys_column($pdo);
    try {
        $stmt = $pdo->query("SHOW COLUMNS FROM users LIKE 'mistral_keys'");
        if (!$stmt->fetch()) {
            $pdo->exec("ALTER TABLE users ADD COLUMN mistral_keys TEXT NULL DEFAULT NULL AFTER gemini_keys");
        }
    } catch (Throwable $e) {
        // Column migration is best-effort for older databases.
    }
}

function schema_marker_path(string $name): string
{
    $safe = preg_replace('/[^a-z0-9_-]/i', '', $name);
    $dir = dirname(__DIR__) . '/storage';
    if (!is_dir($dir)) {
        @mkdir($dir, 0755, true);
    }
    return $dir . '/schema-' . $safe . '.ok';
}

function schema_is_ready(string $name, string $version): bool
{
    $path = schema_marker_path($name);
    if (!is_file($path)) {
        return false;
    }
    return trim((string)@file_get_contents($path)) === $version;
}

function schema_mark_ready(string $name, string $version): void
{
    @file_put_contents(schema_marker_path($name), $version);
}

function progress_state_summary(array $state): array
{
    return [
        'theoryDone' => !empty($state['theoryDone']),
        'examplesDone' => !empty($state['examplesDone']),
        'practiceDone' => !empty($state['practiceDone']),
        'practiceScore' => isset($state['practiceScore']) ? (int)$state['practiceScore'] : null,
    ];
}

function public_user(array $user): array
{
    $pages = teacher_allowed_pages_resolved($user);

    return [
        'id' => (int)$user['id'],
        'username' => $user['username'],
        'full_name' => $user['full_name'],
        'role' => $user['role'],
        'class_name' => $user['class_name'],
        'allowed_pages' => $pages,
        'gemini_keys' => parse_stored_api_keys($user['gemini_keys'] ?? null),
        'mistral_keys' => parse_stored_api_keys($user['mistral_keys'] ?? null),
        'is_active' => (bool)$user['is_active'],
        'registration_status' => $user['registration_status'] ?? ((bool)$user['is_active'] ? 'approved' : 'blocked'),
        'expires_at' => $user['expires_at'],
        'expires_option' => normalize_duration_option($user['expires_option'] ?? 'forever'),
        'last_login_at' => $user['last_login_at'] ?? null,
        'created_at' => $user['created_at'] ?? null,
    ];
}
