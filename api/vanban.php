<?php
require_once __DIR__ . '/pdf_text_extractor.php';
if (!defined('VBD_SKIP_BOOT')) {
    require_once __DIR__ . '/helpers.php';
    session_start();
}

function vbd_optional_user(PDO $pdo): ?array
{
    $userId = (int)($_SESSION['user_id'] ?? 0);
    if ($userId <= 0) return null;
    $stmt = $pdo->prepare('SELECT id, username, full_name, role, is_active, allowed_pages_json FROM users WHERE id = ? LIMIT 1');
    $stmt->execute([$userId]);
    $user = $stmt->fetch();
    if (!$user || !(bool)$user['is_active']) {
        respond(['error' => 'Chức năng quản lý văn bản chỉ dành cho giáo viên hoặc quản trị viên.'], 403);
    }
    $role = (string)($user['role'] ?? '');
    if (!in_array($role, ['teacher', 'admin', 'superadmin'], true)) {
        respond(['error' => 'Chức năng quản lý văn bản chỉ dành cho giáo viên hoặc quản trị viên.'], 403);
    }
    if ($role === 'teacher') {
        $allowed = teacher_allowed_pages_resolved($user);
        if (!in_array('quanlyvanban', $allowed, true)) {
            respond(['error' => 'Tài khoản chưa được cấp quyền Quản lý văn bản.'], 403);
        }
    }
    return $user;
}

function vbd_current_user(PDO $pdo): array
{
    $user = vbd_optional_user($pdo);
    if ($user === null) respond(['error' => 'Vui lòng đăng nhập lại.'], 401);
    return $user;
}

function vbd_is_admin(array $user): bool
{
    $userRole = (string)($user['role'] ?? '');
    return in_array($userRole, ['admin', 'superadmin'], true);
}

function vbd_maybe_ensure_schema(PDO $pdo): void
{
    if (schema_is_ready('vanban', '20260929-v2')) {
        return;
    }
    vbd_ensure_schema($pdo);
    schema_mark_ready('vanban', '20260929-v2');
}

function vbd_ensure_schema(PDO $pdo): void
{
    $pdo->exec("CREATE TABLE IF NOT EXISTS office_documents (
        id INT AUTO_INCREMENT PRIMARY KEY,
        owner_id INT NOT NULL,
        academic_year VARCHAR(40) NOT NULL DEFAULT '',
        direction VARCHAR(12) NOT NULL DEFAULT 'incoming',
        document_number VARCHAR(160) DEFAULT NULL,
        title VARCHAR(500) NOT NULL,
        document_date DATE DEFAULT NULL,
        organization VARCHAR(300) DEFAULT NULL,
        document_type VARCHAR(120) DEFAULT NULL,
        summary_text TEXT DEFAULT NULL,
        source_text MEDIUMTEXT DEFAULT NULL,
        report_required TINYINT(1) NOT NULL DEFAULT 0,
        report_due_at DATE DEFAULT NULL,
        report_status VARCHAR(24) NOT NULL DEFAULT 'not_required',
        report_note TEXT DEFAULT NULL,
        reported_at DATETIME DEFAULT NULL,
        drive_folder_id VARCHAR(160) DEFAULT NULL,
        created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
        updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
        INDEX idx_office_documents_owner (owner_id),
        INDEX idx_office_documents_year (academic_year),
        INDEX idx_office_documents_due (report_due_at),
        INDEX idx_office_documents_direction (direction)
    ) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci");

    $pdo->exec("CREATE TABLE IF NOT EXISTS office_school_years (
        id INT AUTO_INCREMENT PRIMARY KEY,
        name VARCHAR(40) NOT NULL UNIQUE,
        created_by INT NOT NULL,
        created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
        INDEX idx_office_school_years_name (name)
    ) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci");

    try {
        $column = $pdo->query("SHOW COLUMNS FROM office_documents LIKE 'academic_year'")->fetch();
        if (!$column) $pdo->exec("ALTER TABLE office_documents ADD COLUMN academic_year VARCHAR(40) NOT NULL DEFAULT '' AFTER owner_id");
    } catch (Throwable $e) {
        // Existing installations may need the column added manually if ALTER TABLE is restricted.
    }

    try {
        $column = $pdo->query("SHOW COLUMNS FROM office_documents LIKE 'sector'")->fetch();
        if (!$column) {
            $pdo->exec("ALTER TABLE office_documents ADD COLUMN sector VARCHAR(20) NOT NULL DEFAULT 'hanhchinh' AFTER academic_year");
            $pdo->exec("UPDATE office_documents SET sector = 'hanhchinh' WHERE sector IS NULL OR TRIM(sector) = ''");
        }
    } catch (Throwable $e) {
        // Existing installations may need the column added manually if ALTER TABLE is restricted.
    }

    try {
        $pdo->exec("UPDATE office_documents SET sector = 'hanhchinh' WHERE sector IS NULL OR TRIM(sector) = ''");
        $pdo->exec("UPDATE office_documents SET direction = 'incoming' WHERE direction IS NULL OR TRIM(direction) = ''");
        $pdo->exec("UPDATE office_documents SET academic_year = '' WHERE academic_year IS NULL");
    } catch (Throwable $e) {
        // Existing installations may need the column added manually if ALTER TABLE is restricted.
    }

    $pdo->exec("CREATE TABLE IF NOT EXISTS office_document_files (
        id INT AUTO_INCREMENT PRIMARY KEY,
        document_id INT NOT NULL,
        drive_file_id VARCHAR(160) NOT NULL,
        original_name VARCHAR(255) NOT NULL,
        stored_name VARCHAR(255) NOT NULL,
        mime_type VARCHAR(160) DEFAULT NULL,
        size_bytes BIGINT NOT NULL DEFAULT 0,
        view_url TEXT NOT NULL,
        download_url TEXT DEFAULT NULL,
        created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
        INDEX idx_office_document_files_document (document_id)
    ) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci");
}

function vbd_direction(string $value): string
{
    return in_array($value, ['incoming', 'outgoing'], true) ? $value : 'incoming';
}

function vbd_sector(string $value): string
{
    return in_array($value, ['hanhchinh', 'dang', 'chuyenmon'], true) ? $value : 'hanhchinh';
}

function vbd_sector_label(string $sector): string
{
    if ($sector === 'dang') return 'Đảng';
    if ($sector === 'chuyenmon') return 'Chuyên môn';
    return 'Hành chính';
}

/**
 * Phân loại nhanh trước khi gọi AI. Kết quả này là dự phòng để các nguồn nhập
 * tự động (Telegram) vẫn vào đúng khu vực khi file không có text layer.
 */
function vbd_detect_sector(string $source): string
{
    $raw = vbd_preprocess_source($source);
    $text = function_exists('mb_strtolower') ? mb_strtolower($raw, 'UTF-8') : strtolower($raw);
    if (preg_match('/đảng\s*ủy|đảng\s*bộ|chi\s*bộ|chi\s*ủy|ban\s*tuyên\s*giáo|ủy\s*ban\s*kiểm\s*tra|\bubkt\b|\b\d+\s*[-\\/]\s*(?:nq|qđ|hd)\s*[-\\/]\s*(?:đu|cb)\b/ui', $text)) {
        return 'dang';
    }
    if (preg_match('/sở\s*(?:giáo dục|gd[& ]*đt)|phòng\s*(?:giáo dục|gd[& ]*đt)|tổ\s*chuyên\s*môn|dạy\s*học|kiểm\s*tra|thời\s*khóa\s*biểu|học\s*sinh|giáo\s*viên|thi\s*đua/ui', $text)) {
        return 'chuyenmon';
    }
    return 'hanhchinh';
}

function vbd_current_academic_year(?DateTimeInterface $date = null): string
{
    $date ??= new DateTimeImmutable('now');
    $year = (int)$date->format('Y');
    // Năm học Việt Nam bắt đầu từ tháng 8.
    return ((int)$date->format('n') >= 8 ? $year : $year - 1) . '-' . ((int)$date->format('n') >= 8 ? $year + 1 : $year);
}

function vbd_sector_drive_name(string $sector): string
{
    if ($sector === 'dang') return 'DANG';
    if ($sector === 'chuyenmon') return 'CHUYEN_MON';
    return 'HANH_CHINH';
}

function vbd_request_document_ids(array $input): array
{
    $raw = $input['document_ids'] ?? $input['ids'] ?? [];
    if (is_string($raw)) {
        $decoded = json_decode($raw, true);
        $raw = is_array($decoded) ? $decoded : preg_split('/\s*,\s*/', $raw);
    }
    if (!is_array($raw)) $raw = [$raw];
    $ids = [];
    foreach ($raw as $id) {
        $n = (int)$id;
        if ($n > 0) $ids[$n] = $n;
    }
    return array_values($ids);
}

function vbd_target_sector(array $input): string
{
    $target = trim((string)($input['target_sector'] ?? 'chuyenmon'));
    if (!in_array($target, ['hanhchinh', 'dang', 'chuyenmon'], true)) {
        throw new RuntimeException('Lĩnh vực đích không hợp lệ.');
    }
    return $target;
}

function vbd_owned_documents(PDO $pdo, int $ownerId, array $ids, bool $isAdmin = false): array
{
    if (!$ids) throw new RuntimeException('Chưa chọn văn bản.');
    $placeholders = implode(',', array_fill(0, count($ids), '?'));
    if ($isAdmin) {
        $stmt = $pdo->prepare("SELECT * FROM office_documents WHERE id IN ($placeholders)");
        $stmt->execute(array_values($ids));
    } else {
        $stmt = $pdo->prepare("SELECT * FROM office_documents WHERE (owner_id = ? AND id IN ($placeholders)) OR ((owner_id = 0 OR owner_id IS NULL) AND id IN ($placeholders))");
        $stmt->execute(array_merge([$ownerId], $ids, $ids));
    }
    $rows = $stmt->fetchAll();
    if (count($rows) !== count($ids)) {
        throw new RuntimeException('Không tìm thấy văn bản hoặc bạn không có quyền xử lý.');
    }
    return $rows;
}

function vbd_move_local_storage(array $document, string $targetSector): void
{
    $id = (int)($document['id'] ?? 0);
    if ($id < 1) return;
    $from = vbd_local_file_dir($id, $document);
    $next = $document;
    $next['sector'] = $targetSector;
    $to = vbd_local_file_dir($id, $next);
    if ($from === $to || !is_dir($from)) return;
    $parent = dirname($to);
    if (!is_dir($parent) && !@mkdir($parent, 0755, true) && !is_dir($parent)) {
        throw new RuntimeException('Không tạo được thư mục lưu trữ của lĩnh vực đích.');
    }
    if (is_dir($to)) {
        throw new RuntimeException('Thư mục đích đã tồn tại, không chuyển được tệp cục bộ.');
    }
    if (!@rename($from, $to)) {
        throw new RuntimeException('Không chuyển được thư mục tệp cục bộ sang lĩnh vực mới.');
    }
}

function vbd_copy_local_storage(int $fromId, array $fromDoc, int $toId, array $toDoc): void
{
    $fromDir = vbd_local_file_dir($fromId, $fromDoc);
    $toDir = vbd_local_file_dir($toId, $toDoc);
    if (!is_dir($fromDir) || $fromDir === $toDir) return;
    if (!is_dir($toDir) && !@mkdir($toDir, 0755, true) && !is_dir($toDir)) {
        return;
    }
    $items = @scandir($fromDir) ?: [];
    foreach ($items as $item) {
        if ($item === '.' || $item === '..') continue;
        $src = $fromDir . '/' . $item;
        $dst = $toDir . '/' . $item;
        if (is_file($src)) {
            @copy($src, $dst);
        }
    }
}

function vbd_copy_document_files(PDO $pdo, int $fromId, int $toId, array $fromDoc, array $toDoc): void
{
    $stmt = $pdo->prepare('SELECT * FROM office_document_files WHERE document_id = ? ORDER BY id ASC');
    $stmt->execute([$fromId]);
    $insert = $pdo->prepare('INSERT INTO office_document_files (document_id, drive_file_id, original_name, stored_name, mime_type, size_bytes, view_url, download_url) VALUES (?,?,?,?,?,?,?,?)');
    foreach ($stmt->fetchAll() as $file) {
        [$driveId, $storedName, $viewUrl, $downloadUrl] = vbd_duplicate_stored_file($fromId, $toId, $file);
        $insert->execute([
            $toId,
            $driveId,
            $file['original_name'],
            $storedName,
            $file['mime_type'],
            (int)($file['size_bytes'] ?? 0),
            $viewUrl,
            $downloadUrl,
        ]);
    }
    vbd_copy_local_storage($fromId, $fromDoc, $toId, $toDoc);
}

function vbd_status(string $value, bool $required): string
{
    if (!$required) return 'not_required';
    return in_array($value, ['pending', 'in_progress', 'completed', 'aware'], true) ? $value : 'pending';
}

function vbd_date($value): ?string
{
    $value = trim((string)$value);
    if ($value === '') return null;
    $time = strtotime($value);
    return $time ? date('Y-m-d', $time) : null;
}

function vbd_academic_year($value): string
{
    return vbd_truncate(trim((string)$value), 40);
}

function vbd_truncate(string $value, int $length): string
{
    return function_exists('mb_substr') ? mb_substr($value, 0, $length) : substr($value, 0, $length);
}

function vbd_effective_status(array $document): string
{
    if (!(bool)$document['report_required']) return 'not_required';
    if (($document['report_status'] ?? '') === 'completed') return 'completed';
    if (($document['report_status'] ?? '') === 'aware') return 'aware';
    $due = vbd_date($document['report_due_at'] ?? null);
    if ($due && $due < date('Y-m-d')) return 'overdue';
    return ($document['report_status'] ?? '') === 'in_progress' ? 'in_progress' : 'pending';
}

function vbd_document(PDO $pdo, int $id, int $ownerId, bool $isAdmin = false): ?array
{
    if ($isAdmin) {
        $stmt = $pdo->prepare('SELECT * FROM office_documents WHERE id = ? LIMIT 1');
        $stmt->execute([$id]);
    } else {
        $stmt = $pdo->prepare('SELECT * FROM office_documents WHERE id = ? AND (owner_id = ? OR owner_id = 0 OR owner_id IS NULL) LIMIT 1');
        $stmt->execute([$id, $ownerId]);
    }
    $document = $stmt->fetch();
    return $document ?: null;
}

function vbd_files(PDO $pdo, array $ids): array
{
    if (!$ids) return [];
    $placeholders = implode(',', array_fill(0, count($ids), '?'));
    $stmt = $pdo->prepare("SELECT * FROM office_document_files WHERE document_id IN ($placeholders) ORDER BY id ASC");
    $stmt->execute($ids);
    $result = [];
    foreach ($stmt->fetchAll() as $file) $result[(int)$file['document_id']][] = $file;
    return $result;
}

function vbd_preprocess_source(string $source): string
{
    // Chỉ lấy phần đầu văn bản (header thường nằm trong 2000-2500 ký tự đầu)
    $source = function_exists('mb_substr') ? mb_substr($source, 0, 2500) : substr($source, 0, 2500);

    $lines = preg_split('/\R/u', $source) ?: [];
    $skipKeywords = [
        'ký bởi', 'ky boi', 'digitally signed', 'certificate',
        'mã xác thực', 'ma xac thuc', 'signature valid', 'signed by',
        'xác thực bởi', 'xac thuc boi', 'valid from',
        'timestamp', 'ocsp', 'certificate authority',
    ];
    $filtered = [];
    foreach ($lines as $line) {
        $lower = function_exists('mb_strtolower') ? mb_strtolower($line) : strtolower($line);
        $hasDate = (bool)preg_match('/\d{1,2}[\/\-.]\d{1,2}[\/\-.]\d{4}|\d{4}-\d{2}-\d{2}|ngày\s+\d{1,2}\s+tháng/iu', $line);
        $skip = false;
        if (!$hasDate) {
            foreach ($skipKeywords as $keyword) {
                if (str_contains($lower, $keyword)) {
                    $skip = true;
                    break;
                }
            }
        }
        if (!$skip) {
            $filtered[] = trim($line);
        }
    }
    $text = trim(implode("\n", $filtered));
    $text = preg_replace('/[ \t]+/u', ' ', $text) ?? $text;
    $text = preg_replace('/\n{3,}/u', "\n\n", $text) ?? $text;
    return trim($text);
}

function vbd_parse_vn_date(string $text): ?string
{
    if (preg_match('/ngày\s*(\d{1,2})\s*tháng\s*(\d{1,2})\s*năm\s*(\d{4})/iu', $text, $match)) {
        return sprintf('%04d-%02d-%02d', (int)$match[3], (int)$match[2], (int)$match[1]);
    }
    if (preg_match('/\b(\d{1,2})[\/\-.](\d{1,2})[\/\-.](\d{4})\b/', $text, $match)) {
        return sprintf('%04d-%02d-%02d', (int)$match[3], (int)$match[2], (int)$match[1]);
    }
    return null;
}

function vbd_normalize_doc_number(string $raw): string
{
    $raw = trim($raw);
    $raw = preg_replace('/\s*\/\s*/u', '/', $raw) ?? $raw;
    $raw = preg_replace('/\s*-\s*/u', '-', $raw) ?? $raw;
    $raw = preg_replace('/\s*&\s*/u', '&', $raw) ?? $raw;
    $raw = preg_replace('/\s+/u', '', $raw) ?? $raw;
    return $raw;
}

function vbd_is_reference_context(string $before): bool
{
    // Cửa sổ byte có thể cắt giữa ký tự UTF-8; /u sẽ bỏ cả chuỗi nếu còn byte thừa.
    $before = preg_replace('/^[\x80-\xBF]+/', '', $before) ?? $before;
    if (function_exists('mb_check_encoding') && !mb_check_encoding($before, 'UTF-8')) {
        $before = function_exists('mb_convert_encoding') ? (mb_convert_encoding($before, 'UTF-8', 'UTF-8') ?: '') : '';
    }
    $tail = function_exists('mb_substr') ? mb_substr($before, -90) : substr($before, -180);
    if (preg_match('/(?:Địa chỉ|Dia chi|Trụ sở|Tru so)\s*[:\.]?.{0,40}$/ius', $tail)) return true;
    $streetTail = preg_replace('/(?:thành|thị|hành)\s*phố/iu', ' ', $tail) ?? $tail;
    if (preg_match('/(?:đường|ngõ|hẻm|ấp|khu\s*phố|(?<!thành\s)(?<!thị\s)phố)\s+[A-Za-zÀ-ỹ0-9\s]{2,30}.{0,20}$/ius', $streetTail)) return true;
    if (preg_match('/\b(ngày|tháng|năm)\s*$/ius', $tail)) return true;
    return (bool)preg_match('/(Căn cứ|Trên cơ sở|Thực hiện|Thuc hien|Thông tư\s*số|Công văn\s*số|Quyết định\s*số|Nghị quyết\s*số|Hướng dẫn\s*số|theo\s*Công văn|Theo|Tại|V\/v|về việc|triển khai\s+(?:Kế hoạch|Công văn|Quyết định)\s*số).{0,80}$/ius', $tail);
}

function vbd_accept_document_number(string $number): bool
{
    if ($number === '' || !preg_match('/\p{L}/u', $number)) return false;
    return !preg_match('/^(?:0?[1-9]|[12]\d|3[01])\/(?:0?[1-9]|1[0-2])$/', $number);
}

function vbd_prepare_number_token(string $raw): string
{
    if (preg_match('/\R/u', $raw)) {
        $lines = preg_split('/\R/u', $raw) ?: [];
        $kept = [];
        $started = false;
        foreach ($lines as $line) {
            $line = trim($line);
            if ($line === '') {
                if ($started) break;
                continue;
            }
            $symbol = !preg_match('/\p{Ll}/u', $line)
                && !preg_match('/^(QUYẾT|ĐỊNH|THÔNG|BÁO|KẾ|HOẠCH|CỘNG|HÒA|HOÀ|ĐỘC|LẬP|HƯỚNG|DẪN|NGHỊ|CHỈ|THỊ|TỜ|TRÌNH|CÁO|KẾT|LUẬN|BAN|HÀNH|VỀ|VIỆC)$/u', $line)
                && preg_match('/^[\/\-&A-ZÀ-Ỹ0-9.]{1,16}$/u', $line);
            if (!$started) {
                $kept[] = $line;
                $started = true;
                if (!$symbol) break;
                continue;
            }
            if (!$symbol) break;
            $previous = $kept[count($kept) - 1];
            $previousLength = function_exists('mb_strlen') ? mb_strlen($previous) : strlen($previous);
            $dangling = (bool)preg_match('/[\/\-&]$/u', $previous) || $previousLength <= 1;
            $separator = (bool)preg_match('/^[\/\-&]+$/u', $line);
            if (!$dangling && !$separator) break;
            $kept[] = $line;
        }
        $raw = implode('', $kept);
    }
    $number = vbd_normalize_doc_number($raw);
    $number = preg_replace('/\.{2,}.*$/u', '', $number) ?? $number;
    return rtrim($number, '.');
}

function vbd_filename_token(string $token): string
{
    $token = function_exists('mb_strtoupper') ? mb_strtoupper($token, 'UTF-8') : strtoupper($token);
    return str_replace('GDDT', 'GDĐT', $token);
}

function vbd_annot_numbers(string $text): array
{
    if (!preg_match('/ANNOT_TEXT:\s*([^\n]+)/u', $text, $match)) return [];
    if (!preg_match_all('/\b(\d{1,6})\b/u', $match[1], $numbers)) return [];
    return $numbers[1];
}

function vbd_apply_annot_number(string $number, string $head): string
{
    if ($number === '' || !str_starts_with($number, '/')) return $number;
    foreach (vbd_annot_numbers($head) as $digits) {
        if (strlen($digits) >= 3) return $digits . $number;
    }
    return $number;
}

function vbd_find_document_number(string $head): string
{
    $window = function_exists('mb_substr') ? mb_substr($head, 0, 700) : substr($head, 0, 700);
    $sp = '[ \t\r\n]{0,3}';
    $atom = '[A-Za-zÀ-ỹ0-9.&]+';
    $org = $atom . '(?:' . $sp . $atom . '){0,3}';
    $code = '(?:Q[ \t]*Đ|QĐ|QD|KH|CV|TB|NQ|CT|NĐ|ND|HĐ|HD|BC|QC|TT|TTr)';
    $partyCode = '(?:Q[ \t]*Đ|QĐ|QD|NQ|HD|KH|TB|BC|TTr|TT|KL)';
    $patterns = [
        '/(?:Số|So)\s*[:\.]?\s*([0-9]{1,6}' . $sp . '\/' . $sp . '[0-9]{4}' . $sp . '\/' . $sp . $org . '(?:' . $sp . '-' . $sp . $org . ')*)/iu',
        '/(?:Số|So)\s*[:\.]?\s*([0-9]{1,6}' . $sp . '\/' . $sp . $code . '(?:' . $sp . '-' . $sp . $org . ')+)/iu',
        '/(?:Số|So)\s*[:\.]?\s*([0-9]{1,6}' . $sp . '-' . $sp . $partyCode . $sp . '\/' . $sp . $org . '(?:' . $sp . '-' . $sp . $org . ')*)/iu',
        '/(?:Số|So)\s*[:\.]?\s*([0-9]{1,6}' . $sp . '\/' . $sp . $org . '(?:' . $sp . '-' . $sp . $org . ')*)/iu',
        '/(?:Số|So)\s*[:\.]?\s*([0-9]*' . $sp . '[\/\-]' . $sp . $org . '(?:' . $sp . '-' . $sp . $org . ')*)/iu',
        '/\b([0-9]{1,6}' . $sp . '\/' . $sp . '[0-9]{4}' . $sp . '\/' . $sp . $org . '(?:' . $sp . '-' . $sp . $org . ')*)/iu',
        '/\b([0-9]{1,6}' . $sp . '\/' . $sp . $code . '(?:' . $sp . '-' . $sp . $org . ')+)/iu',
        '/\b([0-9]{1,6}' . $sp . '-' . $sp . $partyCode . $sp . '\/' . $sp . $org . '(?:' . $sp . '-' . $sp . $org . ')*)/iu',
    ];
    $candidates = [];
    foreach ($patterns as $pattern) {
        if (!preg_match_all($pattern, $window, $matches, PREG_OFFSET_CAPTURE)) continue;
        foreach ($matches[1] as $part) {
            $pos = (int)$part[1];
            $start = max(0, $pos - 120);
            $before = substr($window, $start, $pos - $start);
            if (vbd_is_reference_context($before)) continue;
            $number = vbd_prepare_number_token((string)$part[0]);
            if (!vbd_accept_document_number($number)) continue;
            $candidates[] = [
                'number' => $number,
                'pos' => $pos,
                'labeled' => (bool)preg_match('/(?:Số|So)\s*[:\.]?\s*$/iu', $before),
            ];
        }
    }
    if (!$candidates) return '';
    usort($candidates, static function (array $left, array $right): int {
        if ($left['labeled'] !== $right['labeled']) return $left['labeled'] ? -1 : 1;
        return $left['pos'] <=> $right['pos'];
    });
    return vbd_apply_annot_number($candidates[0]['number'], $head);
}

function vbd_parse_from_name_and_caption(string $filename, string $caption): array
{
    $result = ['document_number' => '', 'document_type' => '', 'organization' => ''];
    $stem = $filename;
    $stem = preg_replace('/\.pdf$/iu', '', $stem) ?? $stem;
    $stem = preg_replace('/\.(signed|dadongdau)$/iu', '', $stem) ?? $stem;
    $typeByCode = [
        'TT' => 'Thông tư', 'QD' => 'Quyết định', 'QĐ' => 'Quyết định',
        'ND' => 'Nghị định', 'NĐ' => 'Nghị định', 'CT' => 'Chỉ thị',
        'KH' => 'Kế hoạch', 'CV' => 'Công văn', 'TB' => 'Thông báo',
        'NQ' => 'Nghị quyết', 'HD' => 'Hướng dẫn', 'BC' => 'Báo cáo', 'KL' => 'Kết luận',
    ];
    if (preg_match('/(\d+)[_\-\/](\d{4})[_\-\/](TT|QD|QĐ|ND|NĐ|CT)[_\-\/]([A-Za-z0-9]+)/iu', $stem, $match)) {
        $code = strtoupper($match[3]);
        if ($code === 'QD') $code = 'QĐ';
        if ($code === 'ND') $code = 'NĐ';
        $agency = vbd_filename_token($match[4]);
        $result['document_number'] = $match[1] . '/' . $match[2] . '/' . $code . '-' . $agency;
        $result['document_type'] = $typeByCode[$code] ?? '';
        if ($agency === 'BGDĐT') $result['organization'] = 'Bộ Giáo dục và Đào tạo';
    } elseif (preg_match('/(\d+)[_\-\/]([A-Za-z]+)[_\-\/]([A-Za-z]+)/u', $stem, $match)) {
        $middle = strtoupper($match[2]);
        $tail = vbd_filename_token($match[3]);
        if (isset($typeByCode[$middle])) {
            $code = $middle === 'QD' ? 'QĐ' : ($middle === 'ND' ? 'NĐ' : $middle);
            $result['document_number'] = $match[1] . '/' . $code . '-' . $tail;
            $result['document_type'] = $typeByCode[$middle];
        } else {
            $result['document_number'] = $match[1] . '/' . vbd_filename_token($match[2]) . '-' . $tail;
            $result['document_type'] = 'Công văn';
        }
    }
    if (preg_match('/(?:Thông\s*tư|Kế\s*hoạch|Quyết\s*định|Công\s*văn|Thông\s*báo|TT|KH|QĐ|QD|CV|TB)\s+(\d{1,6})\b/iu', $caption, $match)) {
        $word = function_exists('mb_strtolower') ? mb_strtolower($match[0], 'UTF-8') : strtolower($match[0]);
        $captionType = '';
        if (preg_match('/thông\s*tư|^tt\s/iu', $word)) $captionType = 'Thông tư';
        elseif (preg_match('/kế\s*hoạch|^kh\s/iu', $word)) $captionType = 'Kế hoạch';
        elseif (preg_match('/quyết\s*định|^qđ\s|^qd\s/iu', $word)) $captionType = 'Quyết định';
        elseif (preg_match('/công\s*văn|^cv\s/iu', $word)) $captionType = 'Công văn';
        elseif (preg_match('/thông\s*báo|^tb\s/iu', $word)) $captionType = 'Thông báo';
        if ($result['document_type'] === '' && $captionType !== '') $result['document_type'] = $captionType;
        if ($result['document_number'] === '') $result['document_number'] = $match[1];
    }
    return $result;
}

function vbd_document_type_labels(): array
{
    return [
        'KẾ HOẠCH' => 'Kế hoạch',
        'QUYẾT ĐỊNH' => 'Quyết định',
        'THÔNG BÁO' => 'Thông báo',
        'BÁO CÁO' => 'Báo cáo',
        'TỜ TRÌNH' => 'Tờ trình',
        'HƯỚNG DẪN' => 'Hướng dẫn',
        'KẾT LUẬN' => 'Kết luận',
        'NGHỊ QUYẾT' => 'Nghị quyết',
        'QUY ĐỊNH' => 'Quy định',
        'QUY CHẾ' => 'Quy chế',
        'THÔNG TƯ' => 'Thông tư',
        'CHỈ THỊ' => 'Chỉ thị',
    ];
}

function vbd_match_type_line(string $head): ?array
{
    $parts = [];
    foreach (array_keys(vbd_document_type_labels()) as $label) {
        $parts[] = str_replace(' ', '\s+', preg_quote($label, '/'));
    }
    if (!preg_match('/^\s*(' . implode('|', $parts) . ')(?:\s*[:\.\-–—]|\s*$|\s+(?=[A-ZÀ-Ỹ]))/uim', $head, $match, PREG_OFFSET_CAPTURE)) return null;
    $normalized = preg_replace('/\s+/u', ' ', trim((string)$match[1][0])) ?? '';
    if (function_exists('mb_strtoupper')) $normalized = mb_strtoupper($normalized, 'UTF-8');
    $label = vbd_document_type_labels()[$normalized] ?? '';
    if ($label === '') return null;
    return ['label' => $label, 'end' => (int)$match[1][1] + strlen((string)$match[1][0])];
}

function vbd_type_from_number(string $number): string
{
    $map = [
        'KH' => 'Kế hoạch',
        'QĐ' => 'Quyết định',
        'QD' => 'Quyết định',
        'TB' => 'Thông báo',
        'BC' => 'Báo cáo',
        'TTR' => 'Tờ trình',
        'HD' => 'Hướng dẫn',
        'NQ' => 'Nghị quyết',
        'TT' => 'Thông tư',
        'KL' => 'Kết luận',
    ];
    if (!preg_match('/(?:^|[\/\-])(TTr|TT|KH|QĐ|QD|TB|BC|HD|NQ|KL)(?=[\/\-]|$)/iu', $number, $match)
        && !preg_match('/\/(TTr|TT|KH|QĐ|QD|TB|BC|HD|NQ|KL)-/iu', $number, $match)) return '';
    $code = function_exists('mb_strtoupper') ? mb_strtoupper($match[1], 'UTF-8') : strtoupper($match[1]);
    return $map[$code] ?? '';
}

function vbd_title_line_skipped(string $line): bool
{
    if ($line === '' || $line === '-' || $line === '–' || $line === '—') return true;
    if (preg_match('/^(Số|So)\b/iu', $line)) return true;
    if (preg_match('/^(Địa chỉ|Email|Website|Điện thoại|Tel|ĐT\s*:)/iu', $line)) return true;
    if (preg_match('/ngày\s*(?:\d{1,2}\s*)?tháng|\b\d{1,2}[\/\-.]\d{1,2}[\/\-.]\d{4}\b/iu', $line)) return true;
    if (preg_match('/^(Căn cứ|Thực hiện|Điều\s*\d+|Nơi nhận|Kính gửi|Độc lập|Tự do|Hạnh phúc|CỘNG\s*HÒA|CỘNG\s*HOÀ|DỰ THẢO|\d+[\.\)])/iu', $line)) return true;
    if (vbd_match_type_line($line)) return true;
    $letters = preg_match_all('/\p{L}/u', $line);
    return $letters !== false && $letters < 4;
}

function vbd_title_below_type(string $text, int $byteOffset): string
{
    $rest = substr($text, $byteOffset, 1500);
    $lines = preg_split('/\R/u', $rest) ?: [];
    $picked = [];
    foreach ($lines as $line) {
        $line = trim($line);
        if (vbd_title_line_skipped($line)) {
            if ($picked) break;
            continue;
        }
        if ($picked && !preg_match('/^\p{Ll}/u', $line)) break;
        $picked[] = $line;
        if (count($picked) >= 3) break;
    }
    if (!$picked) return '';
    return vbd_truncate(trim(preg_replace('/\s+/u', ' ', implode(' ', $picked)) ?? ''), 500);
}

function vbd_valid_ymd(int $year, int $month, int $day): ?string
{
    if (!checkdate($month, $day, $year)) return null;
    return sprintf('%04d-%02d-%02d', $year, $month, $day);
}

function vbd_without_signature_lines(string $text): string
{
    $lines = preg_split('/\R/u', $text) ?: [];
    $kept = [];
    foreach ($lines as $line) {
        if (preg_match('/(ngày\s*ký|ngay\s*ky|thời\s*gian\s*ký|thoi\s*gian\s*ky|ký\s*số|ky\s*so|signing\s*time|\/M\s*\(\s*D:)/iu', $line)) {
            continue;
        }
        $kept[] = $line;
    }
    return implode("\n", $kept);
}

function vbd_latest_signature_date(string $text): ?string
{
    $found = [];
    if (preg_match_all('/(?:Ngày\s*ký|Ngay\s*ky|Thời\s*gian\s*ký|Thoi\s*gian\s*ky|Signing\s*time)\s*[:\.]?\s*(\d{1,2})[\/\-.](\d{1,2})[\/\-.](\d{4})/iu', $text, $matches, PREG_SET_ORDER)) {
        foreach ($matches as $match) {
            $ymd = vbd_valid_ymd((int)$match[3], (int)$match[2], (int)$match[1]);
            if ($ymd) $found[] = $ymd;
        }
    }
    if (preg_match_all('/(?:Ngày\s*ký|Ngay\s*ky|Thời\s*gian\s*ký|Thoi\s*gian\s*ky|Signing\s*time)\s*[:\.]?\s*(\d{4})-(\d{2})-(\d{2})/iu', $text, $matches, PREG_SET_ORDER)) {
        foreach ($matches as $match) {
            $ymd = vbd_valid_ymd((int)$match[1], (int)$match[2], (int)$match[3]);
            if ($ymd) $found[] = $ymd;
        }
    }
    if (preg_match_all('/\/M\s*\(\s*D:(\d{4})(\d{2})(\d{2})/i', $text, $matches, PREG_SET_ORDER)) {
        foreach ($matches as $match) {
            $ymd = vbd_valid_ymd((int)$match[1], (int)$match[2], (int)$match[3]);
            if ($ymd) $found[] = $ymd;
        }
    }
    if (!$found) return null;
    sort($found);
    return $found[count($found) - 1];
}

function vbd_regex_extract(string $source): array
{
    $signatureDate = vbd_latest_signature_date($source);
    $text = vbd_preprocess_source($source);

    // Chỉ tìm ở phần đầu văn bản (header) để tránh nhầm với nội dung bên trong hoặc chữ ký số
    $head = function_exists('mb_substr') ? mb_substr($text, 0, 1400) : substr($text, 0, 1400);
    $fullForTitle = function_exists('mb_substr') ? mb_substr($text, 0, 2200) : substr($text, 0, 2200);

    $result = [
        'document_number' => '',
        'title' => '',
        'organization' => '',
        'document_type' => '',
        'summary_text' => '',
        'document_date' => null,
        'report_required' => false,
        'report_due_at' => null,
        'sector' => vbd_detect_sector($text),
    ];

    // Tìm số văn bản CHÍNH ở phần rất đầu.
    // Hỗ trợ trường hợp text bị tách (Số: rồi sau đó số), hoặc "Số:1176/..." không khoảng trắng.
    // Bỏ qua nếu số nằm sau từ chỉ dẫn chiếu (Căn cứ, Trên cơ sở, Công văn số...)
    $result['document_number'] = vbd_find_document_number($head);
    $numberHead = function_exists('mb_substr') ? mb_substr($head, 0, 700) : substr($head, 0, 700);

    $numberPatterns = [
        '/(?:^|[\n\r])\s*(?:Số|So)\s*[:\.]?\s*([0-9]{1,6}\s*\/\s*[A-Za-zÀ-ỹ0-9.\-]+)/iu',
        '/(?:ỦY BAN|PHÒNG|TRƯỜNG|BAN)[^\n]{0,60}?\s*(?:Số|So)\s*[:\.]?\s*([0-9]{1,6}\s*\/\s*[A-Za-zÀ-ỹ0-9.\-]+)/iu',
        '/(?:Số|So)\s*(?:văn bản|van ban)?\s*[:\.]?\s*([0-9]{1,6}\s*\/\s*[A-Za-zÀ-ỹ0-9.\-]+)/iu',
    ];
    foreach ($numberPatterns as $pattern) {
        if ($result['document_number'] !== '') break;
        if (preg_match($pattern, $numberHead, $match)) {
            $num = trim(preg_replace('/\s+/u', '', $match[1]) ?? $match[1]);
            // Kiểm tra context: nếu trước số không có từ dẫn chiếu thì lấy
            $pos = mb_strpos($numberHead, $match[0]);
            $contextBefore = $pos !== false ? mb_substr($numberHead, max(0, $pos - 100), min(100, $pos)) : '';
            if (!vbd_is_reference_context($contextBefore)) {
                $result['document_number'] = $num;
                break;
            }
        }
    }

    // Fallback mạnh: chỉ khi 500 ký tự đầu có nhãn "Số" đứng đầu dòng, tránh số trong câu nội dung.
    if (empty($result['document_number']) && preg_match('/(?:^|\n)\s*Số\s*[:\.]?\s*\d/iu', mb_substr($numberHead, 0, 500))) {
        if (preg_match('/\b([0-9]{1,6}\/[A-ZĐA-ZÀ-Ỹ0-9.\-]{2,})\b/u', $numberHead, $match)) {
            $num = $match[1];
            $pos = mb_strpos($numberHead, $num);
            $before = $pos !== false ? mb_substr($numberHead, max(0, $pos - 100), min(100, $pos)) : '';
            if (!vbd_is_reference_context($before) && !preg_match('/(Căn cứ|Thực hiện|triển khai).{0,80}$/ius', $before)) {
                $result['document_number'] = $num;
            }
        }
    }

    // Cứu hộ mạnh cho ký số / text layer lỗi:
    // Nếu thấy "Số" hoặc tên cơ quan ở đầu, quét head để tìm số chính; bỏ số ngay sau căn cứ/triển khai.
    if (empty($result['document_number'])) {
        if (preg_match('/Số\s*[:\.]?\s*([0-9]{3,6}\s*\/\s*[A-Za-zÀ-ỹ0-9.\-]+)/iu', $numberHead, $match)) {
            $pos = mb_strpos($numberHead, $match[1]);
            $before = $pos !== false ? mb_substr($numberHead, max(0, $pos - 80), min(80, $pos)) : '';
            if (!preg_match('/(Căn cứ|Thực hiện|triển khai).{0,80}$/ius', $before)) {
                $result['document_number'] = trim(preg_replace('/\s+/u', '', $match[1]));
            }
        } elseif (preg_match('/\b([0-9]{1,6}\/[A-ZĐA-ZÀ-Ỹ0-9.\-]{2,})\b/u', $numberHead, $match)) {
            $window = $numberHead;
            $pos = mb_strpos($window, $match[1]);
            $before = $pos !== false ? mb_substr($window, max(0, $pos - 80), min(80, $pos)) : '';
            $earlyContext = mb_substr($head, 0, 400);
            if (!preg_match('/(Căn cứ|Thực hiện|triển khai).{0,80}$/ius', $before) && preg_match('/(Số|ỦY BAN|PHƯỜNG|PHÒNG)/iu', $earlyContext)) {
                $result['document_number'] = $match[1];
            }
        }
    }

    // Siêu cứu hộ cuối cùng: quét 500 ký tự đầu nếu có "Số:" nhưng chưa có số; vẫn bỏ số dẫn chiếu.
    if (empty($result['document_number']) && preg_match('/Số\s*[:\.]?/iu', $numberHead)) {
        $rescueWindow = mb_substr($numberHead, 0, 500);
        if (preg_match('/\b(\d{1,6}\/[A-ZĐA-ZÀ-Ỹ0-9.\-]{2,})\b/u', $rescueWindow, $match)) {
            $pos = mb_strpos($rescueWindow, $match[1]);
            $before = $pos !== false ? mb_substr($rescueWindow, max(0, $pos - 80), min(80, $pos)) : '';
            if (!preg_match('/(Căn cứ|Thực hiện|triển khai).{0,80}$/ius', $before)) {
                $result['document_number'] = $match[1];
            }
        }
    }
    if (!vbd_accept_document_number((string)$result['document_number'])) $result['document_number'] = '';

    // Organization: lấy tên cơ quan ở rất đầu, cắt trước khi gặp "Số:"
    $orgPatterns = [
        '/((?:ỦY BAN NHÂN DÂN|UBND|PHÒNG GIÁO DỤC|PHÒNG GD|PHONG GD|PHÒNG|PHONG|TRƯỜNG|TRUONG|BAN THƯỜNG VỤ|BAN CHẤP HÀNH|ĐẢNG ỦY|DANG UY|ĐẢNG BỘ|CHI BỘ|CHI UY|SỞ GD|PGD|BỘ GD)[^\n]{0,80}?)(?:\n|Số|:)/iu',
        '/((?:ỦY BAN NHÂN DÂN|UBND|PHÒNG GIÁO DỤC|PHÒNG GD|PHONG GD|PHÒNG|PHONG|TRƯỜNG|TRUONG)[^\n]{0,100})/iu',
    ];
    foreach ($orgPatterns as $pattern) {
        if (preg_match($pattern, $head, $match)) {
            $org = trim(preg_replace('/\s+/u', ' ', $match[1]) ?? $match[1]);
            // Loại bỏ phần "Số" nếu bị dính
            $org = preg_replace('/\s*Số\s*:?\s*.*$/iu', '', $org);
            if (strlen($org) >= 4) {
                $result['organization'] = vbd_truncate($org, 300);
                break;
            }
        }
    }

    $headForType = function_exists('mb_substr') ? mb_substr($head, 0, 1200) : substr($head, 0, 1200);
    if (preg_match('/(?:^|\n)\s*(?:Căn cứ|Điều\s*1\b|I\.\s*MỤC ĐÍCH|Nơi nhận)/iu', $headForType, $typeCut, PREG_OFFSET_CAPTURE)) {
        $headForType = substr($headForType, 0, (int)$typeCut[0][1]);
    }
    $typeLine = vbd_match_type_line($headForType);
    if ($typeLine) {
        $result['document_type'] = $typeLine['label'];
        $result['title'] = vbd_title_below_type($head, (int)$typeLine['end']);
    }
    if ($result['document_type'] === '') $result['document_type'] = vbd_type_from_number($result['document_number']);
    if ($result['document_type'] === '' && preg_match('/kính\s*gửi\s*:/iu', $head) && preg_match('/(?:V\/v|Về việc|VE VIEC)/iu', $head)) {
        $result['document_type'] = 'Công văn';
    }
    if ($result['document_type'] === '' && $result['document_number'] !== '' && preg_match('/Kính\s*gửi\s*:/iu', $head)) {
        $result['document_type'] = 'Công văn';
    }

    // Tìm NGÀY BAN HÀNH ở header, trước mọi căn cứ dẫn chiếu.
    $headerForDate = vbd_without_signature_lines($text);
    $dateHead = mb_substr($headerForDate, 0, 900);
    if (preg_match('/Căn cứ|Thực hiện\s+Công văn|Theo\s+Quyết định/iu', $dateHead, $cut, PREG_OFFSET_CAPTURE)) {
        $dateHead = substr($dateHead, 0, (int)$cut[0][1]);
    }

    // Ưu tiên pattern có "Hồ Nai, ngày" hoặc tương tự ngay đầu
    if (preg_match('/[A-Za-zÀ-ỹ\.\s]+\s*,\s*ngày\s*(\d{1,2})\s*tháng\s*(\d{1,2})\s*năm\s*(\d{4})/iu', $dateHead, $m)) {
        $result['document_date'] = sprintf('%04d-%02d-%02d', (int)$m[3], (int)$m[2], (int)$m[1]);
    } elseif (preg_match('/ngày\s*(\d{1,2})\s*tháng\s*(\d{1,2})\s*năm\s*(\d{4})/iu', $dateHead, $m)) {
        $result['document_date'] = sprintf('%04d-%02d-%02d', (int)$m[3], (int)$m[2], (int)$m[1]);
    } elseif (preg_match('/ngày\s*tháng\s*(\d{1,2})\s*năm\s*(\d{4})/iu', $dateHead, $m)) {
        $month = (int)$m[1];
        $year = (int)$m[2];
        $monthKey = sprintf('%04d-%02d', $year, $month);
        $annotDay = 0;
        foreach (vbd_annot_numbers($text) as $digits) {
            $day = (int)$digits;
            if ($day >= 1 && $day <= 31 && strlen($digits) <= 2 && checkdate($month, $day, $year)) {
                $annotDay = $day;
                break;
            }
        }
        if ($annotDay > 0) {
            $result['document_date'] = sprintf('%04d-%02d-%02d', $year, $month, $annotDay);
        } elseif (is_string($signatureDate) && str_starts_with($signatureDate, $monthKey)) {
            $result['document_date'] = $signatureDate;
        } else {
            $result['document_date'] = sprintf('%04d-%02d-01', $year, $month);
        }
    }

    if (empty($result['document_date'])) {
        $result['document_date'] = vbd_parse_vn_date($dateHead);
    }
    if (empty($result['document_date']) && $signatureDate) {
        $result['document_date'] = $signatureDate;
    }

    if ($result['title'] === '') {
        $titleWindow = function_exists('mb_substr') ? mb_substr($fullForTitle, 0, 1500) : substr($fullForTitle, 0, 1500);
        if (preg_match('/(?:V\/v|Về việc|Trích yếu|VE VIEC)\s*[:\.]?\s*([^\n]{8,300})/iu', $titleWindow, $match, PREG_OFFSET_CAPTURE)) {
            $pos = (int)$match[0][1];
            $before = substr($titleWindow, max(0, $pos - 40), 40);
            if (!preg_match('/(?:Căn cứ|Nơi nhận)\s*$/iu', $before)) {
                $result['title'] = vbd_truncate(trim((string)$match[1][0]), 500);
            }
        }
    }

    if (preg_match('/(?:báo cáo|bao cao|hoàn thành trước|hạn nộp|hạn báo cáo|đề nghị báo cáo)/iu', $text)) {
        $result['report_required'] = true;
    }
    if (preg_match('/(?:trước ngày|hạn|deadline|hoàn thành trước)[^\n]{0,40}?ngày\s*(\d{1,2})\s*tháng\s*(\d{1,2})\s*năm\s*(\d{4})/iu', $text, $match)) {
        $result['report_due_at'] = sprintf('%04d-%02d-%02d', (int)$match[3], (int)$match[2], (int)$match[1]);
    }

    if ($result['title'] !== '' && $result['summary_text'] === '') {
        $result['summary_text'] = vbd_truncate($result['title'], 500);
    }

    // Luôn giữ summary ngắn gọn, không đổ cả thân văn bản
    if (!empty($result['summary_text']) && mb_strlen($result['summary_text']) > 250) {
        $result['summary_text'] = mb_substr(trim($result['summary_text']), 0, 220) . '...';
    }

    return $result;
}

function vbd_parse_document(string $source): array
{
    $cleanSource = vbd_preprocess_source($source);
    if (mb_strlen($cleanSource) < 20) {
        throw new RuntimeException('Nội dung văn bản quá ngắn. Chọn PDF có lớp chữ hoặc dán phần đầu văn bản.');
    }

    $parsed = vbd_regex_extract($cleanSource);

    // Dọn dẹp summary nếu bị tràn (tránh đổ cả thân văn bản vào tóm tắt)
    if (!empty($parsed['summary_text']) && mb_strlen($parsed['summary_text']) > 280) {
        $parsed['summary_text'] = mb_substr($parsed['summary_text'], 0, 280) . '...';
    }

    // Luôn thử AI cho vanban (quan trọng với ký số / text layer hỗn loạn)
    $aiResult = vbd_try_ai_document_extract($cleanSource);
    if ($aiResult && is_array($aiResult)) {
        $numBad = empty($parsed['document_number']) || 
                  str_starts_with((string)$parsed['document_number'], '/') || 
                  strlen((string)$parsed['document_number']) < 6;

        $hasBodyReference = (bool)preg_match('/(Căn cứ|Trên cơ sở|Công văn số|theo Công văn)/iu', mb_substr($cleanSource, 0, 1200));

        // Dùng AI để sửa nếu regex lấy số kém hoặc có dấu hiệu tham chiếu bên trong
        if ($numBad || empty($parsed['document_date']) || $hasBodyReference) {
            if (!empty($aiResult['document_number'])) $parsed['document_number'] = $aiResult['document_number'];
            if (!empty($aiResult['document_date']))   $parsed['document_date']   = $aiResult['document_date'];
            $parsed['provider'] = 'cloudflare_workers_ai';
            $parsed['model'] = $aiResult['model'] ?? 'document';
            $parsed['note'] = 'Tự nhận diện bằng AI (đã sửa header bị lỗi do ký số / text layer).';
        }
        // Luôn bổ sung các trường còn thiếu (đặc biệt là trích yếu trang đầu) từ AI
        if (empty($parsed['title']) && !empty($aiResult['title'])) {
            $parsed['title'] = $aiResult['title'];
            if (empty($parsed['provider'])) {
                $parsed['provider'] = 'cloudflare_workers_ai';
                $parsed['model'] = $aiResult['model'] ?? 'document';
            }
        }
        if (empty($parsed['organization']) && !empty($aiResult['organization'])) {
            $parsed['organization'] = $aiResult['organization'];
        }
        if (empty($parsed['document_type']) && !empty($aiResult['document_type'])) {
            $parsed['document_type'] = $aiResult['document_type'];
        }
        if (empty($parsed['summary_text']) && !empty($aiResult['summary_text'])) {
            $parsed['summary_text'] = $aiResult['summary_text'];
        } elseif (empty($parsed['summary_text']) && !empty($parsed['title'])) {
            $parsed['summary_text'] = vbd_truncate((string)$parsed['title'], 250);
        }
        if (in_array(($aiResult['sector'] ?? ''), ['hanhchinh', 'chuyenmon', 'dang'], true)) {
            $parsed['sector'] = $aiResult['sector'];
        }
    }

    $parsed['document_date'] = vbd_date($parsed['document_date'] ?? null);
    $parsed['report_due_at'] = vbd_date($parsed['report_due_at'] ?? null);

    if (empty($parsed['provider'])) {
        $parsed['provider'] = 'parser';
        $parsed['model'] = '';
    }

    $filled = array_filter([
        $parsed['document_number'] ?? '',
        $parsed['title'] ?? '',
        $parsed['organization'] ?? '',
        $parsed['document_type'] ?? '',
    ], static fn($v) => trim((string)$v) !== '');
    $count = count($filled);
    $parsed['confidence'] = $count >= 3 ? 'high' : ($count >= 2 ? 'medium' : 'low');
    if (empty($parsed['note'])) {
        $parsed['note'] = $count >= 2
            ? 'Tự nhận diện từ nội dung văn bản. Kiểm tra trước khi lưu.'
            : 'Chỉ nhận diện được ít trường — bổ sung thủ công số văn bản, ngày ban hành, trích yếu.';
    }

    return $parsed;
}

function vbd_try_ai_document_extract(string $source): ?array
{
    // Lấy cấu hình Worker từ config (giống ai_explain)
    $workerUrl = '';
    $secret = '';

    if (defined('CLOUDFLARE_AI_WORKER_URL')) {
        $workerUrl = rtrim(trim((string)CLOUDFLARE_AI_WORKER_URL), '/');
    }
    if (defined('CLOUDFLARE_AI_WORKER_SECRET')) {
        $secret = trim((string)CLOUDFLARE_AI_WORKER_SECRET);
    }

    // Fallback đọc từ global_config.json nếu chưa có
    if (!$workerUrl || !$secret) {
        $globalFile = dirname(__DIR__) . '/global_config.json';
        if (is_file($globalFile)) {
            $g = json_decode((string)@file_get_contents($globalFile), true);
            if (is_array($g)) {
                if (empty($workerUrl) && !empty($g['cloudflare_worker_url'])) {
                    $workerUrl = rtrim(trim($g['cloudflare_worker_url']), '/');
                }
                if (empty($secret) && !empty($g['cloudflare_worker_secret'])) {
                    $secret = trim($g['cloudflare_worker_secret']);
                }
            }
        }
    }

    if (!$workerUrl || !$secret) {
        return null;
    }

    $payload = [
        'mode' => 'document',
        'text' => mb_substr($source, 0, 1800),  // Chỉ gửi phần đầu để AI tập trung header
    ];

    $ch = curl_init($workerUrl . '/chat');
    curl_setopt_array($ch, [
        CURLOPT_RETURNTRANSFER => true,
        CURLOPT_POST => true,
        CURLOPT_TIMEOUT => 35,
        CURLOPT_HTTPHEADER => [
            'Content-Type: application/json',
            'X-Giangbai-Worker-Secret: ' . $secret,
        ],
        CURLOPT_POSTFIELDS => json_encode($payload, JSON_UNESCAPED_UNICODE),
    ]);

    $raw = curl_exec($ch);
    $status = curl_getinfo($ch, CURLINFO_HTTP_CODE);
    curl_close($ch);

    if ($status < 200 || $status >= 300 || !$raw) {
        return null;
    }

    $resp = json_decode($raw, true);
    if (!is_array($resp) || empty($resp['ok']) || empty($resp['answer'])) {
        return null;
    }

    // Worker trả về JSON string trong answer
    $json = json_decode($resp['answer'], true);
    if (!is_array($json)) {
        return null;
    }

    return [
        'document_number' => trim((string)($json['document_number'] ?? '')),
        'title' => trim((string)($json['title'] ?? '')),
        'organization' => trim((string)($json['organization'] ?? '')),
        'document_type' => trim((string)($json['document_type'] ?? '')),
        'document_date' => $json['document_date'] ?? null,
        'summary_text' => trim((string)($json['summary_text'] ?? '')),
        'sector' => vbd_sector((string)($json['sector'] ?? 'hanhchinh')),
        'model' => $resp['model'] ?? 'document',
    ];
}

function vbd_local_storage_enabled(): bool
{
    if (defined('VANBAN_LOCAL_STORAGE_FALLBACK')) {
        return (bool)VANBAN_LOCAL_STORAGE_FALLBACK;
    }
    return true;
}

function vbd_local_storage_root(): string
{
    $custom = defined('VANBAN_LOCAL_STORAGE_DIR') ? trim((string)VANBAN_LOCAL_STORAGE_DIR) : '';
    $candidates = array_values(array_filter([
        $custom !== '' ? rtrim($custom, '/\\') : '',
        dirname(__DIR__) . '/storage/vanban',
        __DIR__ . '/storage/vanban',
    ]));
    foreach ($candidates as $path) {
        if (is_dir($path) && is_writable($path)) return $path;
        if (@mkdir($path, 0755, true) && is_dir($path) && is_writable($path)) return $path;
    }
    return $candidates[0] ?? (dirname(__DIR__) . '/storage/vanban');
}

function vbd_request_base_url(): string
{
    $scheme = (!empty($_SERVER['HTTPS']) && $_SERVER['HTTPS'] !== 'off') ? 'https' : 'http';
    $host = trim((string)($_SERVER['HTTP_HOST'] ?? 'localhost'));
    $scriptDir = str_replace('\\', '/', dirname((string)($_SERVER['SCRIPT_NAME'] ?? '/api/vanban.php')));
    $root = rtrim(str_replace('/api', '', $scriptDir), '/');
    return $scheme . '://' . $host . ($root !== '' ? $root . '/' : '/');
}

function vbd_local_file_dir(int $documentId, array $document): string
{
    $sector = vbd_sector((string)($document['sector'] ?? 'hanhchinh'));
    $year = preg_replace('/[^0-9-]/', '', (string)($document['academic_year'] ?? 'NAM_HOC')) ?: 'NAM_HOC';
    return vbd_local_storage_root() . '/' . $sector . '/' . $year . '/' . $documentId;
}

function vbd_local_file_path(int $documentId, array $document, string $storedName): string
{
    return vbd_local_file_dir($documentId, $document) . '/' . $storedName;
}

function vbd_local_file_url(int $documentId, string $storedName, bool $download = false): string
{
    $url = vbd_request_base_url() . 'api/vanban.php?action=file&document_id=' . $documentId . '&name=' . rawurlencode($storedName);
    return $download ? $url . '&download=1' : $url;
}

function vbd_is_local_file_id(string $fileId): bool
{
    return str_starts_with(trim($fileId), 'local:');
}

function vbd_local_file_id(int $documentId, string $storedName): string
{
    $clean = basename(str_replace(['\\', '/', "\0"], ['', '', ''], trim($storedName)));
    $prefix = 'local:' . $documentId . ':';
    $candidate = $prefix . $clean;
    if ($clean !== '' && vbd_text_len($candidate) <= 160) {
        return $candidate;
    }
    return $prefix . substr(sha1($storedName . '|' . $documentId), 0, 24);
}

function vbd_is_staging_file_id(string $fileId): bool
{
    return str_starts_with(trim($fileId), 'staging:');
}

function vbd_text_len(string $value): int
{
    return function_exists('mb_strlen') ? mb_strlen($value, 'UTF-8') : strlen($value);
}

function vbd_text_cut(string $value, int $length): string
{
    if ($length < 1) return '';
    return function_exists('mb_substr') ? mb_substr($value, 0, $length, 'UTF-8') : substr($value, 0, $length);
}

function vbd_staging_root(): string
{
    $root = rtrim(vbd_local_storage_root(), '/\\') . '/staging';
    if (!is_dir($root) && !@mkdir($root, 0755, true) && !is_dir($root)) {
        throw new RuntimeException('Không tạo được thư mục staging trên hosting.');
    }
    $htaccess = $root . '/.htaccess';
    if (!is_file($htaccess)) {
        @file_put_contents($htaccess, "Require all denied\nDeny from all\n");
    }
    return $root;
}

function vbd_staging_dir(int $documentId): string
{
    if ($documentId < 1) throw new RuntimeException('Thiếu mã văn bản để lưu tệp đệm.');
    $dir = vbd_staging_root() . '/' . $documentId;
    if (!is_dir($dir) && !@mkdir($dir, 0755, true) && !is_dir($dir)) {
        throw new RuntimeException('Không tạo được thư mục staging của văn bản.');
    }
    return $dir;
}

function vbd_staging_disk_path(int $documentId, string $storedName): string
{
    $name = basename(str_replace(['\\', '/'], '', $storedName));
    return rtrim(vbd_local_storage_root(), '/\\') . '/staging/' . $documentId . '/' . $name;
}

function vbd_fit_stored_name(int $documentId, string $storedName): string
{
    $storedName = basename(str_replace(['\\', '/', "\0"], ['', '', ''], trim($storedName)));
    if ($storedName === '' || $storedName === '.' || $storedName === '..') $storedName = 'van-ban';
    $max = 160 - vbd_text_len('staging:' . $documentId . ':');
    if ($max < 12) $max = 12;
    $maxBytes = 180;
    if (vbd_text_len($storedName) <= $max && strlen($storedName) <= $maxBytes) return $storedName;
    $ext = pathinfo($storedName, PATHINFO_EXTENSION);
    $suffix = $ext !== '' ? ('.' . $ext) : '';
    if (vbd_text_len($suffix) > 16) $suffix = vbd_text_cut($suffix, 16);
    $hash = substr(sha1($storedName), 0, 8);
    $room = $max - vbd_text_len($suffix) - vbd_text_len($hash) - 1;
    $base = $room > 0 ? rtrim(vbd_text_cut($storedName, $room), " .-") : '';
    while ($base !== '' && strlen($base . '-' . $hash . $suffix) > $maxBytes) {
        $base = rtrim(vbd_text_cut($base, max(0, vbd_text_len($base) - 4)), " .-");
    }
    $fitted = ($base !== '' ? $base . '-' : '') . $hash . $suffix;
    if (vbd_text_len($fitted) > $max || strlen($fitted) > $maxBytes) $fitted = $hash . $suffix;
    if (vbd_text_len($fitted) > $max || strlen($fitted) > $maxBytes) $fitted = vbd_text_cut($hash, $max);
    return $fitted;
}

function vbd_staging_marker(int $documentId, string $storedName): string
{
    $marker = 'staging:' . $documentId . ':' . $storedName;
    if (vbd_text_len($marker) > 160) {
        throw new RuntimeException('Tên tệp đệm vượt quá độ dài cột drive_file_id.');
    }
    return $marker;
}

function vbd_unique_staging_name(int $documentId, string $storedName): string
{
    $storedName = vbd_fit_stored_name($documentId, $storedName);
    $dir = vbd_staging_dir($documentId);
    $candidate = $storedName;
    for ($i = 2; $i <= 50 && is_file($dir . '/' . $candidate); $i++) {
        $ext = pathinfo($storedName, PATHINFO_EXTENSION);
        $suffix = $ext !== '' ? ('.' . $ext) : '';
        $stem = $suffix !== '' && str_ends_with($storedName, $suffix) ? substr($storedName, 0, -strlen($suffix)) : $storedName;
        $candidate = vbd_fit_stored_name($documentId, $stem . '-' . $i . $suffix);
    }
    if (is_file($dir . '/' . $candidate)) {
        $candidate = vbd_fit_stored_name($documentId, $storedName . '-' . bin2hex(random_bytes(3)));
    }
    return $candidate;
}

function vbd_remove_empty_staging_dir(int $documentId): void
{
    if ($documentId < 1) return;
    $dir = rtrim(vbd_local_storage_root(), '/\\') . '/staging/' . $documentId;
    if (!is_dir($dir)) return;
    $items = @scandir($dir) ?: [];
    foreach ($items as $item) {
        if ($item === '.' || $item === '..' || $item === '.htaccess') continue;
        return;
    }
    @rmdir($dir);
}

function vbd_place_upload_file(string $tmpName, string $dest): bool
{
    if (is_uploaded_file($tmpName)) return move_uploaded_file($tmpName, $dest);
    if (!vbd_is_tmp_upload_path($tmpName)) return false;
    return @copy($tmpName, $dest);
}

function vbd_staging_max_bytes(): int
{
    $cap = 64 * 1024 * 1024;
    foreach ([
        vbd_parse_ini_size((string)(ini_get('upload_max_filesize') ?: '')),
        vbd_parse_ini_size((string)(ini_get('post_max_size') ?: '')),
    ] as $limit) {
        if ($limit > 0) $cap = min($cap, $limit);
    }
    return max(1024 * 1024, $cap);
}

function vbd_store_staging_upload(PDO $pdo, int $documentId, array $document, array $file, int $index): array
{
    require_once __DIR__ . '/google_drive.php';
    $mime = drive_detect_mime($file['tmp_name'], (string)$file['name'], (string)$file['type']);
    $rawName = drive_safe_name(
        ($document['document_number'] ?: 'VB-' . $documentId) . ' - ' . ($document['title'] ?? 'Van ban') . ' - ' . ($index + 1) . ' - ' . $file['name'],
        'van-ban'
    );
    $storedName = vbd_unique_staging_name($documentId, $rawName);
    $dest = vbd_staging_dir($documentId) . '/' . $storedName;
    $tmpName = (string)$file['tmp_name'];
    $placed = vbd_place_upload_file($tmpName, $dest);
    if (!$placed) {
        $tmpReal = realpath($tmpName);
        $stageReal = realpath(vbd_staging_root());
        $prefix = $stageReal ? rtrim($stageReal, '/\\') . DIRECTORY_SEPARATOR : '';
        if ($tmpReal && $prefix !== '' && str_starts_with($tmpReal, $prefix) && is_file($tmpReal)) {
            $placed = @copy($tmpReal, $dest);
        }
    }
    if (!$placed) {
        throw new RuntimeException('Không lưu được tệp vào thư mục đệm trên hosting.');
    }
    $marker = vbd_staging_marker($documentId, $storedName);
    $viewUrl = vbd_local_file_url($documentId, $storedName, false);
    $downloadUrl = vbd_local_file_url($documentId, $storedName, true);
    $insert = $pdo->prepare('INSERT INTO office_document_files (document_id, drive_file_id, original_name, stored_name, mime_type, size_bytes, view_url, download_url) VALUES (?,?,?,?,?,?,?,?)');
    $insert->execute([
        $documentId,
        $marker,
        (string)$file['name'],
        $storedName,
        $mime,
        (int)$file['size'],
        $viewUrl,
        $downloadUrl,
    ]);
    return [
        'id' => (int)$pdo->lastInsertId(),
        'document_id' => $documentId,
        'file_id' => $marker,
        'drive_file_id' => $marker,
        'original_name' => (string)$file['name'],
        'stored_name' => $storedName,
        'mime_type' => $mime,
        'size_bytes' => (int)$file['size'],
        'view_url' => $viewUrl,
        'download_url' => $downloadUrl,
        'storage' => 'staging',
    ];
}

function vbd_stage_part_path(int $documentId, int $index): string
{
    if ($documentId < 1 || $index < 0 || $index > 200) {
        throw new RuntimeException('Phần tệp đệm không hợp lệ.');
    }
    $dir = vbd_staging_root() . '/_incoming/' . $documentId;
    if (!is_dir($dir) && !@mkdir($dir, 0755, true) && !is_dir($dir)) {
        throw new RuntimeException('Không tạo được thư mục nhận tệp.');
    }
    return $dir . '/' . $index . '.part';
}

function vbd_stage_base64_chunk(PDO $pdo, array $document, array $upload): ?array
{
    $name = basename(str_replace(['\\', '/', "\0"], ['', '', ''], trim((string)($upload['name'] ?? ''))));
    $size = (int)($upload['size'] ?? 0);
    $offset = (int)($upload['offset'] ?? 0);
    $index = (int)($upload['index'] ?? 0);
    $final = vbd_boolish($upload['final'] ?? false);
    if ($name === '' || $size < 1 || $offset < 0) {
        throw new RuntimeException('Thiếu thông tin phần tệp.');
    }
    $maxBytes = vbd_staging_max_bytes();
    if ($size > $maxBytes) {
        throw new RuntimeException('Mỗi tệp không được vượt quá ' . ($maxBytes / 1024 / 1024) . ' MB.');
    }
    $raw = base64_decode((string)($upload['data'] ?? ''), true);
    if ($raw === false || $raw === '') throw new RuntimeException('Dữ liệu tệp không hợp lệ.');
    if (strlen($raw) > 1024 * 1024) throw new RuntimeException('Mỗi phần tệp không được vượt quá 1 MB.');
    if ($offset + strlen($raw) > $size) throw new RuntimeException('Phần tệp vượt kích thước đã khai báo.');
    $part = vbd_stage_part_path((int)$document['id'], $index);
    if ($offset === 0) {
        if (file_put_contents($part, $raw) === false) throw new RuntimeException('Không ghi được tệp đệm.');
    } else {
        $current = is_file($part) ? (int)filesize($part) : -1;
        if ($current !== $offset) throw new RuntimeException('Thứ tự phần tệp không khớp. Hãy lưu lại.');
        $handle = fopen($part, 'ab');
        if (!$handle) throw new RuntimeException('Không mở được tệp đệm.');
        $written = fwrite($handle, $raw);
        fclose($handle);
        if ($written !== strlen($raw)) throw new RuntimeException('Không ghi đủ phần tệp.');
    }
    if (!$final) return null;
    clearstatcache(true, $part);
    if ((int)filesize($part) !== $size) {
        @unlink($part);
        throw new RuntimeException('Tệp tải lên chưa đủ dữ liệu.');
    }
    require_once __DIR__ . '/google_drive.php';
    $invalid = drive_validate_upload($part, $name);
    if ($invalid) {
        @unlink($part);
        throw new RuntimeException($invalid);
    }
    try {
        return vbd_store_staging_upload($pdo, (int)$document['id'], $document, [
            'name' => $name,
            'type' => (string)($upload['type'] ?? ''),
            'tmp_name' => $part,
            'error' => UPLOAD_ERR_OK,
            'size' => $size,
        ], $index);
    } finally {
        @unlink($part);
        $incomingDir = dirname($part);
        $left = @scandir($incomingDir) ?: [];
        if (count(array_diff($left, ['.', '..'])) === 0) @rmdir($incomingDir);
    }
}

function vbd_stage_uploaded_files(PDO $pdo, array $document, array $files): array
{
    $id = (int)($document['id'] ?? 0);
    if ($id < 1) throw new RuntimeException('Hãy lưu văn bản trước khi đưa tệp vào staging.');
    $maxBytes = vbd_staging_max_bytes();
    $staged = [];
    foreach ($files as $index => $file) {
        vbd_validate_upload_file($file, $maxBytes);
        $staged[] = vbd_store_staging_upload($pdo, $id, $document, $file, (int)$index);
    }
    return $staged;
}

function vbd_upload_staged_to_drive(string $folderId, string $storedName, string $mime, string $path): array
{
    require_once __DIR__ . '/google_drive.php';
    $handler = $GLOBALS['vbd_drive_upload_handler'] ?? null;
    if (is_callable($handler)) {
        $drive = $handler($folderId, $storedName, $mime, $path);
        if (!is_array($drive) || trim((string)($drive['file_id'] ?? '')) === '') {
            throw new RuntimeException('Google Drive không trả về mã tệp.');
        }
        return $drive;
    }
    return drive_upload_file($folderId, $storedName, $mime, $path);
}

function vbd_sync_staging_record(PDO $pdo, array &$document, array $file): array
{
    $rawId = trim((string)($file['drive_file_id'] ?? ''));
    if (!vbd_is_staging_file_id($rawId)) return $file;
    $documentId = (int)($document['id'] ?? 0);
    $storedName = basename(str_replace(['\\', '/'], '', (string)($file['stored_name'] ?? '')));
    $path = vbd_staging_disk_path($documentId, $storedName);
    if ($storedName === '' || !is_file($path)) {
        throw new RuntimeException('Không tìm thấy tệp đệm để đồng bộ lên Google Drive.');
    }
    $folderId = trim((string)($document['drive_folder_id'] ?? ''));
    if ($folderId === '') {
        $folderId = vbd_drive_folder($document);
        $pdo->prepare('UPDATE office_documents SET drive_folder_id=? WHERE id=?')->execute([$folderId, $documentId]);
        $document['drive_folder_id'] = $folderId;
    }
    $mime = trim((string)($file['mime_type'] ?? '')) ?: 'application/octet-stream';
    $drive = vbd_upload_staged_to_drive($folderId, $storedName, $mime, $path);
    $driveId = trim((string)($drive['file_id'] ?? ''));
    if ($driveId === '' || vbd_is_staging_file_id($driveId) || vbd_is_local_file_id($driveId)) {
        throw new RuntimeException('Google Drive không trả về mã tệp hợp lệ.');
    }
    $viewUrl = trim((string)($drive['view_url'] ?? '')) ?: ('https://drive.google.com/file/d/' . $driveId . '/view');
    $downloadUrl = trim((string)($drive['download_url'] ?? '')) ?: ('https://drive.google.com/uc?export=download&id=' . $driveId);
    $pdo->prepare('UPDATE office_document_files SET drive_file_id=?, view_url=?, download_url=?, mime_type=? WHERE id=? AND document_id=?')->execute([
        $driveId,
        $viewUrl,
        $downloadUrl,
        trim((string)($drive['mime_type'] ?? '')) ?: $mime,
        (int)$file['id'],
        $documentId,
    ]);
    @unlink($path);
    vbd_remove_empty_staging_dir($documentId);
    $stmt = $pdo->prepare('SELECT * FROM office_document_files WHERE id=? AND document_id=? LIMIT 1');
    $stmt->execute([(int)$file['id'], $documentId]);
    $updated = $stmt->fetch();
    if (!$updated) throw new RuntimeException('Không đọc lại được tệp sau khi đồng bộ Google Drive.');
    return $updated;
}

function vbd_sync_drive_request(PDO $pdo, array $user, array $input): array
{
    $fileRowId = (int)($input['file_id'] ?? 0);
    $documentId = (int)($input['document_id'] ?? 0);
    $records = [];
    if ($fileRowId > 0) {
        $stmt = $pdo->prepare('SELECT * FROM office_document_files WHERE id = ? LIMIT 1');
        $stmt->execute([$fileRowId]);
        $row = $stmt->fetch();
        if (!$row) throw new RuntimeException('Không tìm thấy tệp đính kèm.');
        $documentId = (int)$row['document_id'];
        $records[] = $row;
    }
    $document = vbd_document($pdo, $documentId, (int)$user['id'], vbd_is_admin($user));
    if (!$document) throw new RuntimeException('Không tìm thấy văn bản hoặc bạn không có quyền.');
    if (!$records) {
        $stmt = $pdo->prepare('SELECT * FROM office_document_files WHERE document_id = ? ORDER BY id ASC');
        $stmt->execute([$documentId]);
        $records = array_values(array_filter(
            $stmt->fetchAll(),
            static fn(array $row): bool => vbd_is_staging_file_id((string)($row['drive_file_id'] ?? ''))
        ));
        if (!$records) throw new RuntimeException('Văn bản không còn tệp nào đang chờ đồng bộ.');
    }
    $synced = [];
    foreach ($records as $record) {
        if ((int)$record['document_id'] !== (int)$document['id']) {
            throw new RuntimeException('Tệp không thuộc văn bản này.');
        }
        $synced[] = vbd_sync_staging_record($pdo, $document, $record);
    }
    return [
        'ok' => true,
        'synced' => true,
        'file' => $synced[count($synced) - 1],
        'files' => $synced,
    ];
}

function vbd_copy_staging_file(int $fromId, int $toId, string $storedName): array
{
    $storedName = basename(str_replace(['\\', '/'], '', $storedName));
    $src = vbd_staging_disk_path($fromId, $storedName);
    if ($storedName === '' || !is_file($src)) {
        throw new RuntimeException('Không tìm thấy tệp đệm để sao chép.');
    }
    $destName = vbd_unique_staging_name($toId, $storedName);
    $dest = vbd_staging_dir($toId) . '/' . $destName;
    if (!@copy($src, $dest)) throw new RuntimeException('Không sao chép được tệp đệm sang văn bản mới.');
    return [
        'drive_file_id' => vbd_staging_marker($toId, $destName),
        'stored_name' => $destName,
        'view_url' => vbd_local_file_url($toId, $destName, false),
        'download_url' => vbd_local_file_url($toId, $destName, true),
    ];
}

function vbd_duplicate_stored_file(int $fromId, int $toId, array $file): array
{
    $driveId = (string)($file['drive_file_id'] ?? '');
    $storedName = (string)($file['stored_name'] ?? '');
    $viewUrl = (string)($file['view_url'] ?? '');
    $downloadUrl = (string)($file['download_url'] ?? '');
    if (vbd_is_local_file_id($driveId)) {
        $viewUrl = vbd_local_file_url($toId, $storedName, false);
        $downloadUrl = vbd_local_file_url($toId, $storedName, true);
    } elseif (vbd_is_staging_file_id($driveId)) {
        $copied = vbd_copy_staging_file($fromId, $toId, $storedName);
        $driveId = $copied['drive_file_id'];
        $storedName = $copied['stored_name'];
        $viewUrl = $copied['view_url'];
        $downloadUrl = $copied['download_url'];
    }
    return [$driveId, $storedName, $viewUrl, $downloadUrl];
}

function vbd_hosted_file_path(int $documentId, array $document, array $record): ?string
{
    $storedName = basename(str_replace(['\\', '/'], '', (string)($record['stored_name'] ?? '')));
    if ($storedName === '') return null;
    $rawId = (string)($record['drive_file_id'] ?? '');
    if (vbd_is_staging_file_id($rawId)) {
        $path = vbd_staging_disk_path($documentId, $storedName);
        return is_file($path) ? $path : null;
    }
    if (vbd_is_local_file_id($rawId)) {
        $path = vbd_local_file_path($documentId, $document, $storedName);
        return is_file($path) ? $path : null;
    }
    return null;
}

function vbd_clean_orphan_staging(PDO $pdo): void
{
    try {
        $root = rtrim(vbd_local_storage_root(), '/\\') . '/staging';
        if (!is_dir($root)) return;
        $rows = $pdo->query('SELECT document_id, stored_name, drive_file_id FROM office_document_files')->fetchAll();
        $tracked = [];
        foreach ($rows as $row) {
            $name = basename(str_replace(['\\', '/'], '', (string)($row['stored_name'] ?? '')));
            $docId = (int)($row['document_id'] ?? 0);
            if ($name === '' || $docId < 1) continue;
            $tracked[$docId . '/' . $name] = trim((string)($row['drive_file_id'] ?? ''));
        }
        $dirs = @scandir($root) ?: [];
        foreach ($dirs as $dirName) {
            if ($dirName === '.' || $dirName === '..' || $dirName === '.htaccess') continue;
            $dirPath = $root . '/' . $dirName;
            if ($dirName === '_incoming' && is_dir($dirPath)) {
                $docDirs = @scandir($dirPath) ?: [];
                foreach ($docDirs as $docName) {
                    if ($docName === '.' || $docName === '..') continue;
                    $docPath = $dirPath . '/' . $docName;
                    if (!is_dir($docPath)) continue;
                    $parts = @scandir($docPath) ?: [];
                    foreach ($parts as $partName) {
                        if ($partName === '.' || $partName === '..') continue;
                        $partPath = $docPath . '/' . $partName;
                        if (!is_file($partPath)) continue;
                        $partTime = @filemtime($partPath);
                        if ($partTime !== false && (time() - $partTime) > 86400) @unlink($partPath);
                    }
                    $left = @scandir($docPath) ?: [];
                    if (count(array_diff($left, ['.', '..'])) === 0) @rmdir($docPath);
                }
                continue;
            }
            if (!is_dir($dirPath) || !preg_match('/^\d+$/', $dirName)) continue;
            $files = @scandir($dirPath) ?: [];
            foreach ($files as $fileName) {
                if ($fileName === '.' || $fileName === '..' || $fileName === '.htaccess') continue;
                $full = $dirPath . '/' . $fileName;
                if (!is_file($full)) continue;
                $key = $dirName . '/' . $fileName;
                if (array_key_exists($key, $tracked)) {
                    $fileId = $tracked[$key];
                    if ($fileId !== '' && !vbd_is_staging_file_id($fileId) && !vbd_is_local_file_id($fileId)) {
                        @unlink($full);
                    }
                    continue;
                }
                $mtime = @filemtime($full);
                if ($mtime !== false && (time() - $mtime) > 86400) @unlink($full);
            }
            vbd_remove_empty_staging_dir((int)$dirName);
        }
    } catch (Throwable $e) {
        // Danh sách văn bản vẫn phải trả về khi dọn rác gặp lỗi.
    }
}

function vbd_documents_have_drive_files(array $documents, array $filesByDocument): bool
{
    foreach ($documents as $document) {
        $docId = (int)($document['id'] ?? 0);
        foreach (($filesByDocument[$docId] ?? []) as $file) {
            $fileId = trim((string)($file['drive_file_id'] ?? ''));
            if ($fileId !== '' && !vbd_is_local_file_id($fileId) && !vbd_is_staging_file_id($fileId)) {
                return true;
            }
        }
    }
    return false;
}

function vbd_is_upload_validation_error(Throwable $e): bool
{
    $msg = $e->getMessage();
    $needles = [
        'Có tệp tải lên bị lỗi',
        'không được vượt quá',
        'Tệp tải lên không hợp lệ',
        'định dạng tệp',
        'Chưa chọn tệp',
    ];
    foreach ($needles as $needle) {
        if (str_contains($msg, $needle)) return true;
    }
    return false;
}

function vbd_should_fallback_to_local(Throwable $e): bool
{
    if (!vbd_local_storage_enabled() || vbd_is_upload_validation_error($e)) return false;
    return true;
}

function vbd_parse_ini_size(string $value): int
{
    $value = trim($value);
    if ($value === '') return 0;
    if (preg_match('/^(\d+(?:\.\d+)?)\s*([KMG])?$/i', $value, $match)) {
        $amount = (float)$match[1];
        $unit = strtoupper($match[2] ?? '');
        $mult = $unit === 'G' ? 1024 * 1024 * 1024 : ($unit === 'M' ? 1024 * 1024 : ($unit === 'K' ? 1024 : 1));
        return (int)floor($amount * $mult);
    }
    return (int)$value;
}

function vbd_upload_chunk_bytes(): int
{
    $configured = defined('VANBAN_UPLOAD_CHUNK_MB') ? max(1, (int)VANBAN_UPLOAD_CHUNK_MB) : 4;
    $chunk = $configured * 1024 * 1024;
    $uploadMax = vbd_parse_ini_size((string)(ini_get('upload_max_filesize') ?: ''));
    $postMax = vbd_parse_ini_size((string)(ini_get('post_max_size') ?: ''));
    foreach ([$uploadMax, $postMax] as $phpLimit) {
        if ($phpLimit > 0) {
            // Leave headroom for multipart fields and headers on shared hosting.
            $safe = max(256 * 1024, $phpLimit - 256 * 1024);
            $chunk = min($chunk, $safe);
        }
    }
    return max(256 * 1024, $chunk);
}

function vbd_upload_sessions(): array
{
    if (!isset($_SESSION['vbd_upload_sessions']) || !is_array($_SESSION['vbd_upload_sessions'])) {
        $_SESSION['vbd_upload_sessions'] = [];
    }
    return $_SESSION['vbd_upload_sessions'];
}

function vbd_store_upload_session(array $session): string
{
    $id = bin2hex(random_bytes(16));
    $sessions = vbd_upload_sessions();
    $session['expires_at'] = time() + 7200;
    $sessions[$id] = $session;
    $_SESSION['vbd_upload_sessions'] = $sessions;
    return $id;
}

function vbd_get_upload_session(string $id, int $userId): ?array
{
    $sessions = vbd_upload_sessions();
    $session = $sessions[$id] ?? null;
    if (!is_array($session)) return null;
    if ((int)($session['user_id'] ?? 0) !== $userId) return null;
    if ((int)($session['expires_at'] ?? 0) < time()) return null;
    return $session;
}

function vbd_delete_upload_session(string $id): void
{
    $sessions = vbd_upload_sessions();
    unset($sessions[$id]);
    $_SESSION['vbd_upload_sessions'] = $sessions;
}

function vbd_probe_drive_ready(): ?string
{
    require_once __DIR__ . '/google_drive.php';
    drive_http_set_profile('fast');
    try {
        drive_assert_upload_ready();
        return null;
    } catch (Throwable $e) {
        return $e->getMessage();
    } finally {
        drive_http_set_profile('default');
    }
}

function vbd_boolish($value): bool
{
    if (is_bool($value)) return $value;
    $normalized = strtolower(trim((string)$value));
    return in_array($normalized, ['1', 'true', 'on', 'yes'], true);
}

function vbd_upload_ini_hint(): string
{
    $uploadMb = (int)(ini_get('upload_max_filesize') ?: 0);
    $postMb = (int)(ini_get('post_max_size') ?: 0);
    if ($uploadMb <= 0 && $postMb <= 0) return '';
    return ' Giới hạn hosting hiện tại: upload_max_filesize='
        . (ini_get('upload_max_filesize') ?: '?')
        . ', post_max_size='
        . (ini_get('post_max_size') ?: '?')
        . '.';
}

function vbd_upload_error_message(int $code, string $name): string
{
    $label = $name !== '' ? ('“' . $name . '”') : 'tệp';
    return match ($code) {
        UPLOAD_ERR_INI_SIZE => 'Tệp ' . $label . ' vượt upload_max_filesize trên hosting.' . vbd_upload_ini_hint(),
        UPLOAD_ERR_FORM_SIZE => 'Tệp ' . $label . ' vượt giới hạn form upload.' . vbd_upload_ini_hint(),
        UPLOAD_ERR_PARTIAL => 'Tệp ' . $label . ' chỉ tải lên được một phần. Thử lại.',
        UPLOAD_ERR_NO_FILE => 'Hosting không nhận được nội dung tệp ' . $label . '. Kiểm tra post_max_size/upload_max_filesize.' . vbd_upload_ini_hint(),
        UPLOAD_ERR_NO_TMP_DIR => 'Hosting thiếu thư mục tạm để nhận tệp upload.',
        UPLOAD_ERR_CANT_WRITE => 'Hosting không ghi được tệp tạm khi nhận upload.',
        UPLOAD_ERR_EXTENSION => 'Hosting chặn loại tệp này bằng extension PHP.',
        default => 'Có tệp tải lên bị lỗi (mã ' . $code . ').',
    };
}

function vbd_is_tmp_upload_path(string $tmpName): bool
{
    if ($tmpName === '' || !is_readable($tmpName)) return false;
    if (is_uploaded_file($tmpName)) return true;
    $tmpDir = realpath(sys_get_temp_dir());
    $real = realpath($tmpName);
    return $tmpDir && $real && str_starts_with($real, $tmpDir);
}

function vbd_validate_upload_file(array $file, int $maxBytes): void
{
    $name = trim((string)($file['name'] ?? ''));
    $error = (int)($file['error'] ?? UPLOAD_ERR_NO_FILE);
    if ($error !== UPLOAD_ERR_OK) {
        throw new RuntimeException(vbd_upload_error_message($error, $name));
    }
    if ((int)$file['size'] < 1 || (int)$file['size'] > $maxBytes) {
        throw new RuntimeException('Mỗi tệp không được vượt quá ' . ($maxBytes / 1024 / 1024) . ' MB.');
    }
    if (!vbd_is_tmp_upload_path((string)($file['tmp_name'] ?? ''))) {
        throw new RuntimeException('Tệp tải lên không hợp lệ hoặc hosting chưa nhận được tệp.' . vbd_upload_ini_hint());
    }
    require_once __DIR__ . '/google_drive.php';
    if ($invalid = drive_validate_upload($file['tmp_name'], (string)$file['name'])) {
        throw new RuntimeException($invalid);
    }
}

function vbd_store_local_upload(int $documentId, array $document, array $file, int $index): array
{
    require_once __DIR__ . '/google_drive.php';
    $dir = vbd_local_file_dir($documentId, $document);
    if (!is_dir($dir) && !@mkdir($dir, 0755, true) && !is_dir($dir)) {
        throw new RuntimeException('Không tạo được thư mục lưu tệp trên hosting.');
    }
    $mime = drive_detect_mime($file['tmp_name'], (string)$file['name'], (string)$file['type']);
    $rawStoredName = drive_safe_name(
        ($document['document_number'] ?: 'VB-' . $documentId) . ' - ' . $document['title'] . ' - ' . ($index + 1) . ' - ' . $file['name'],
        'van-ban'
    );
    $storedName = vbd_fit_stored_name($documentId, $rawStoredName);
    $dest = vbd_local_file_path($documentId, $document, $storedName);
    if (!move_uploaded_file($file['tmp_name'], $dest)) {
        throw new RuntimeException('Không lưu được tệp trên hosting.');
    }
    return [
        'file_id' => vbd_local_file_id($documentId, $storedName),
        'stored_name' => $storedName,
        'mime_type' => $mime,
        'view_url' => vbd_local_file_url($documentId, $storedName),
        'download_url' => vbd_local_file_url($documentId, $storedName, true),
        'storage' => 'local',
    ];
}

function vbd_upload_local_files(PDO $pdo, int $id, array $document, array $files, int $maxBytes, ?string $driveError = null): void
{
    $insert = $pdo->prepare('INSERT INTO office_document_files (document_id, drive_file_id, original_name, stored_name, mime_type, size_bytes, view_url, download_url) VALUES (?,?,?,?,?,?,?,?)');
    $uploaded = [];
    foreach ($files as $index => $file) {
        vbd_validate_upload_file($file, $maxBytes);
        $stored = vbd_store_local_upload($id, $document, $file, $index);
        $insert->execute([
            $id,
            $stored['file_id'],
            $file['name'],
            $stored['stored_name'],
            $stored['mime_type'],
            (int)$file['size'],
            $stored['view_url'],
            $stored['download_url'],
        ]);
        $uploaded[] = $stored;
    }
    respond([
        'ok' => true,
        'files' => $uploaded,
        'storage' => 'local',
        'upload_backend' => 'vanban-local-fallback-v3',
        'drive_error' => $driveError,
        'message' => 'Google Drive chưa kết nối được — đã lưu ' . count($uploaded) . ' tệp trên hosting. Khi Drive hoạt động, tải lại tệp để đồng bộ.',
    ]);
}

function vbd_drive_folder(array $document): string
{
    require_once __DIR__ . '/google_drive.php';
    $root = defined('GOOGLE_DRIVE_ROOT_FOLDER_ID') ? trim((string)GOOGLE_DRIVE_ROOT_FOLDER_ID) : '';
    if ($root === '') throw new RuntimeException('Chưa cấu hình GOOGLE_DRIVE_ROOT_FOLDER_ID trên hosting.');
    $rootFolder = drive_get_or_create_folder($root, '04_QUAN_LY_VAN_BAN');
    $year = vbd_academic_year($document['academic_year'] ?? '');
    if ($year === '') throw new RuntimeException('Cần chọn năm học trước khi tải tệp lên Google Drive.');
    $sectorFolder = drive_get_or_create_folder($rootFolder, vbd_sector_drive_name(vbd_sector((string)($document['sector'] ?? 'hanhchinh'))));
    $yearFolder = drive_get_or_create_folder($sectorFolder, 'NAM_HOC_' . drive_safe_name($year, 'NAM_HOC'));
    $kindFolder = drive_get_or_create_folder($yearFolder, $document['direction'] === 'outgoing' ? 'VAN_BAN_DI' : 'VAN_BAN_DEN');
    $label = trim((string)($document['document_number'] ?? '')) ?: ('VB-' . (int)$document['id']);
    return drive_get_or_create_folder($kindFolder, drive_safe_name($label . ' - ' . $document['title'], 'Van ban'));
}

function vbd_uploaded_files(string $key): array
{
    if (empty($_FILES[$key])) return [];
    $input = $_FILES[$key];
    if (!is_array($input['name'])) return [$input];
    $files = [];
    foreach ($input['name'] as $index => $name) {
        $files[] = [
            'name' => $name,
            'type' => $input['type'][$index] ?? '',
            'tmp_name' => $input['tmp_name'][$index] ?? '',
            'error' => $input['error'][$index] ?? UPLOAD_ERR_NO_FILE,
            'size' => $input['size'][$index] ?? 0,
        ];
    }
    return $files;
}

function vbd_collect_uploaded_files(): array
{
    $files = vbd_uploaded_files('files');
    if ($files) return $files;
    foreach (array_keys($_FILES) as $key) {
        if ($key === 'files' || str_starts_with($key, 'files')) {
            $found = vbd_uploaded_files($key);
            if ($found) return $found;
        }
    }
    return [];
}

function vbd_drive_file_shared(PDO $pdo, array $file, string $resolvedId): bool
{
    $rowId = (int)($file['id'] ?? 0);
    $candidates = array_values(array_unique(array_filter([
        trim((string)($file['drive_file_id'] ?? '')),
        trim($resolvedId),
    ], static fn(string $value): bool => $value !== '' && !vbd_is_local_file_id($value) && !vbd_is_staging_file_id($value))));
    if (!$candidates) return false;
    $placeholders = implode(',', array_fill(0, count($candidates), '?'));
    $stmt = $pdo->prepare("SELECT COUNT(*) FROM office_document_files WHERE id <> ? AND drive_file_id IN ($placeholders)");
    $stmt->execute(array_merge([$rowId], $candidates));
    return (int)$stmt->fetchColumn() > 0;
}

function vbd_delete_document_file_storage(int $documentId, array $document, array $file, ?PDO $pdo = null): ?string
{
    $label = trim((string)($file['original_name'] ?? 'Tệp đính kèm'));
    $rawId = (string)($file['drive_file_id'] ?? '');
    if (vbd_is_staging_file_id($rawId)) {
        $storedName = trim((string)($file['stored_name'] ?? ''));
        if ($storedName !== '') {
            $path = vbd_staging_disk_path($documentId, $storedName);
            if (is_file($path) && !@unlink($path)) {
                return $label . ': không xóa được tệp đệm trên hosting';
            }
            vbd_remove_empty_staging_dir($documentId);
        }
        return null;
    }
    if (vbd_is_local_file_id($rawId)) {
        $storedName = trim((string)($file['stored_name'] ?? ''));
        if ($storedName !== '') {
            $path = vbd_local_file_path($documentId, $document, $storedName);
            if (is_file($path) && !@unlink($path)) {
                return $label . ': không xóa được tệp trên hosting';
            }
        }
        return null;
    }

    require_once __DIR__ . '/google_drive.php';
    $fileId = drive_resolve_file_id(
        $rawId,
        (string)($file['view_url'] ?? ''),
        (string)($file['download_url'] ?? '')
    );
    if ($fileId === '') {
        return $label . ': không xác định được mã tệp trên Drive';
    }
    global $pdo;
    if ($pdo instanceof PDO && $rawId !== '') {
        $checkStmt = $pdo->prepare('SELECT COUNT(*) FROM office_document_files WHERE drive_file_id = ? AND document_id != ?');
        $checkStmt->execute([$rawId, $documentId]);
        if ((int)$checkStmt->fetchColumn() > 0) {
            return null;
        }
    }
    try {
        drive_delete_file($fileId);
    } catch (Throwable $fileError) {
        return $label . ': ' . $fileError->getMessage();
    }
    return null;
}

function vbd_save_document(PDO $pdo, array $user, array $input): array
{
    $id = (int)($input['id'] ?? 0);
    $title = trim((string)($input['title'] ?? ''));
    if ($title === '') throw new RuntimeException('Cần nhập trích yếu hoặc tên văn bản.');
    $academicYear = vbd_academic_year($input['academic_year'] ?? '');
    if ($academicYear === '') throw new RuntimeException('Cần chọn năm học cho văn bản.');
    $yearStmt = $pdo->prepare('SELECT id FROM office_school_years WHERE name = ? LIMIT 1');
    $yearStmt->execute([$academicYear]);
    if (!$yearStmt->fetch()) throw new RuntimeException('Năm học chưa có trong danh mục. Hãy tạo năm học trước.');
    $direction = vbd_direction((string)($input['direction'] ?? 'incoming'));
    $sector = vbd_sector((string)($input['sector'] ?? $_GET['sector'] ?? 'hanhchinh'));
    $required = vbd_boolish($input['report_required'] ?? false);
    $status = vbd_status((string)($input['report_status'] ?? ''), $required);
    $values = [
        $academicYear,
        $sector,
        $direction,
        trim((string)($input['document_number'] ?? '')) ?: null,
        vbd_truncate($title, 500),
        vbd_date($input['document_date'] ?? null),
        trim((string)($input['organization'] ?? '')) ?: null,
        trim((string)($input['document_type'] ?? '')) ?: null,
        trim((string)($input['summary_text'] ?? '')) ?: null,
        trim((string)($input['source_text'] ?? '')) ?: null,
        $required ? 1 : 0,
        $required ? vbd_date($input['report_due_at'] ?? null) : null,
        $status,
        trim((string)($input['report_note'] ?? '')) ?: null,
    ];
    if ($id > 0) {
        if (!vbd_document($pdo, $id, (int)$user['id'], vbd_is_admin($user))) throw new RuntimeException('Không tìm thấy văn bản cần sửa.');
        $reportedAt = $status === 'completed' ? date('Y-m-d H:i:s') : null;
        $stmt = $pdo->prepare('UPDATE office_documents SET academic_year=?, sector=?, direction=?, document_number=?, title=?, document_date=?, organization=?, document_type=?, summary_text=?, source_text=?, report_required=?, report_due_at=?, report_status=?, report_note=?, reported_at=? WHERE id=? AND owner_id=?');
        $stmt->execute(array_merge($values, [$reportedAt, $id, (int)$user['id']]));
    } else {
        $reportedAt = $status === 'completed' ? date('Y-m-d H:i:s') : null;
        $stmt = $pdo->prepare('INSERT INTO office_documents (owner_id, academic_year, sector, direction, document_number, title, document_date, organization, document_type, summary_text, source_text, report_required, report_due_at, report_status, report_note, reported_at) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)');
        $stmt->execute(array_merge([(int)$user['id']], $values, [$reportedAt]));
        $id = (int)$pdo->lastInsertId();
    }
    $document = vbd_document($pdo, $id, (int)$user['id'], vbd_is_admin($user));
    if (!$document) throw new RuntimeException('Không đọc lại được văn bản sau khi lưu.');
    return $document;
}

function vbd_process_document_upload(PDO $pdo, int $id, array $document, array $files, int $maxBytes): void
{
    try {
        foreach ($files as $file) {
            vbd_validate_upload_file($file, $maxBytes);
        }
    } catch (Throwable $e) {
        respond(['error' => $e->getMessage(), 'upload_backend' => 'vanban-local-fallback-v3'], 422);
    }

    $driveProbeError = vbd_local_storage_enabled() ? vbd_probe_drive_ready() : null;
    if ($driveProbeError !== null) {
        try {
            vbd_upload_local_files($pdo, $id, $document, $files, $maxBytes, $driveProbeError);
        } catch (Throwable $localError) {
            respond([
                'error' => 'Google Drive: ' . $driveProbeError . ' | Lưu trên hosting: ' . $localError->getMessage(),
                'upload_backend' => 'vanban-local-fallback-v3',
            ], 502);
        }
    }

    try {
        require_once __DIR__ . '/google_drive.php';
        $folderId = trim((string)($document['drive_folder_id'] ?? '')) ?: vbd_drive_folder($document);
        if (empty($document['drive_folder_id'])) {
            $pdo->prepare('UPDATE office_documents SET drive_folder_id=? WHERE id=?')->execute([$folderId, $id]);
        }
        $insert = $pdo->prepare('INSERT INTO office_document_files (document_id, drive_file_id, original_name, stored_name, mime_type, size_bytes, view_url, download_url) VALUES (?,?,?,?,?,?,?,?)');
        $uploaded = [];
        foreach ($files as $index => $file) {
            $mime = drive_detect_mime($file['tmp_name'], (string)$file['name'], (string)$file['type']);
            $storedName = drive_safe_name(($document['document_number'] ?: 'VB-' . $id) . ' - ' . $document['title'] . ' - ' . ($index + 1) . ' - ' . $file['name'], 'van-ban');
            $drive = drive_upload_file($folderId, $storedName, $mime, $file['tmp_name']);
            $insert->execute([$id, $drive['file_id'], $file['name'], $drive['stored_name'], $drive['mime_type'] ?? $mime, (int)$file['size'], $drive['view_url'], $drive['download_url']]);
            $uploaded[] = $drive;
        }
        respond([
            'ok' => true,
            'files' => $uploaded,
            'storage' => 'drive',
            'upload_backend' => 'vanban-local-fallback-v3',
            'message' => 'Đã lưu ' . count($uploaded) . ' tệp lên Google Drive.',
        ]);
    } catch (Throwable $e) {
        if (vbd_should_fallback_to_local($e)) {
            try {
                vbd_upload_local_files($pdo, $id, $document, $files, $maxBytes, $e->getMessage());
            } catch (Throwable $localError) {
                respond([
                    'error' => 'Google Drive: ' . $e->getMessage() . ' | Lưu trên hosting: ' . $localError->getMessage(),
                    'upload_backend' => 'vanban-local-fallback-v3',
                ], 502);
            }
        }
        respond([
            'error' => $e->getMessage(),
            'upload_backend' => 'vanban-local-fallback-v3',
        ], 502);
    }
}

/** Store a file already downloaded by a trusted server integration (for example Telegram). */
function vbd_store_downloaded_document_file(PDO $pdo, array $document, string $path, string $originalName, string $declaredMime = ''): array
{
    $id = (int)($document['id'] ?? 0);
    if ($id < 1 || !is_file($path) || !is_readable($path)) throw new RuntimeException('Tệp tích hợp không hợp lệ.');
    $size = (int)filesize($path);
    $maxBytes = (defined('SUBMISSION_MAX_FILE_MB') ? max(1, (int)SUBMISSION_MAX_FILE_MB) : 25) * 1024 * 1024;
    if ($size < 1 || $size > $maxBytes) throw new RuntimeException('Tệp vượt giới hạn lưu trữ của hệ thống.');
    require_once __DIR__ . '/google_drive.php';
    if ($invalid = drive_validate_upload($path, $originalName)) throw new RuntimeException($invalid);
    $mime = drive_detect_mime($path, $originalName, $declaredMime);
    $rawStoredName = drive_safe_name(
        ((string)($document['document_number'] ?? '') ?: 'VB-' . $id) . ' - ' . (string)($document['title'] ?? 'Van ban') . ' - 1 - ' . $originalName,
        'van-ban'
    );
    $storedName = vbd_fit_stored_name($id, $rawStoredName);
    $insert = $pdo->prepare('INSERT INTO office_document_files (document_id, drive_file_id, original_name, stored_name, mime_type, size_bytes, view_url, download_url) VALUES (?,?,?,?,?,?,?,?)');
    $driveProbeError = vbd_local_storage_enabled() ? vbd_probe_drive_ready() : null;
    try {
        if ($driveProbeError !== null) {
            throw new RuntimeException($driveProbeError);
        }
        $folderId = trim((string)($document['drive_folder_id'] ?? '')) ?: vbd_drive_folder($document);
        if (empty($document['drive_folder_id'])) {
            $pdo->prepare('UPDATE office_documents SET drive_folder_id=? WHERE id=?')->execute([$folderId, $id]);
        }
        $drive = drive_upload_file($folderId, $storedName, $mime, $path);
        $insert->execute([$id, $drive['file_id'], $originalName, $drive['stored_name'], $drive['mime_type'] ?? $mime, $size, $drive['view_url'], $drive['download_url']]);
        return ['storage' => 'drive'] + $drive;
    } catch (Throwable $error) {
        if (!vbd_local_storage_enabled()) throw $error;
        $dir = vbd_local_file_dir($id, $document);
        if (!is_dir($dir) && !@mkdir($dir, 0755, true) && !is_dir($dir)) throw new RuntimeException('Không tạo được thư mục lưu tệp trên hosting.');
        $destination = vbd_local_file_path($id, $document, $storedName);
        if (!@copy($path, $destination)) throw new RuntimeException('Không lưu được tệp Telegram trên hosting.');
        $fileId = vbd_local_file_id($id, $storedName);
        $viewUrl = vbd_local_file_url($id, $storedName);
        $downloadUrl = vbd_local_file_url($id, $storedName, true);
        $insert->execute([$id, $fileId, $originalName, $storedName, $mime, $size, $viewUrl, $downloadUrl]);
        return ['storage' => 'local', 'file_id' => $fileId, 'stored_name' => $storedName, 'mime_type' => $mime, 'view_url' => $viewUrl, 'download_url' => $downloadUrl, 'drive_error' => $error->getMessage()];
    }
}

if (defined('VBD_SKIP_BOOT')) {
    return;
}

vbd_maybe_ensure_schema($pdo);
$action = (string)($_GET['action'] ?? $_POST['action'] ?? 'list');

$readActions = ['list', 'file', 'reminder_count', 'drive_check'];
$user = in_array($action, $readActions, true) ? vbd_optional_user($pdo) : vbd_current_user($pdo);

if ($action === 'reminder_count') {
    if ($user === null) {
        $stmt = $pdo->query('SELECT report_required, report_due_at, report_status FROM office_documents');
    } else {
        $stmt = $pdo->prepare('SELECT report_required, report_due_at, report_status FROM office_documents WHERE owner_id = ?');
        $stmt->execute([(int)$user['id']]);
    }
    $today = new DateTime('today');
    $count = 0;
    foreach ($stmt->fetchAll() as $document) {
        if (!((int)($document['report_required'] ?? 0))) continue;
        if (in_array(($document['report_status'] ?? ''), ['completed', 'aware'], true)) continue;
        $dueRaw = trim((string)($document['report_due_at'] ?? ''));
        if ($dueRaw === '') continue;
        try {
            $due = new DateTime($dueRaw);
        } catch (Throwable $e) {
            continue;
        }
        $days = (int)$today->diff($due)->format('%r%a');
        if ($days <= 7) $count++;
    }
    respond(['ok' => true, 'count' => $count, 'is_guest' => $user === null]);
}

if ($action === 'list') {
    vbd_clean_orphan_staging($pdo);
    $sectorFilter = trim((string)($_GET['sector'] ?? ''));
    $where = [];
    $params = [];
    if ($user !== null && !vbd_is_admin($user)) {
        $where[] = '(owner_id = ? OR owner_id = 0 OR owner_id IS NULL)';
        $params[] = (int)$user['id'];
    }
    if ($sectorFilter !== '') {
        $sectorFilter = vbd_sector($sectorFilter);
        if ($sectorFilter === 'hanhchinh') {
            $where[] = "(sector = 'hanhchinh' OR sector IS NULL OR sector = '')";
        } else {
            $where[] = 'sector = ?';
            $params[] = $sectorFilter;
        }
    }
    $sql = 'SELECT * FROM office_documents';
    if ($where) $sql .= ' WHERE ' . implode(' AND ', $where);
    $sql .= ' ORDER BY COALESCE(report_due_at, document_date, DATE(created_at)) ASC, id DESC';
    $stmt = $pdo->prepare($sql);
    $stmt->execute($params);
    $documents = $stmt->fetchAll();
    $files = vbd_files($pdo, array_map(static fn(array $row): int => (int)$row['id'], $documents));
    foreach ($documents as &$document) {
        $document['files'] = $files[(int)$document['id']] ?? [];
        $document['effective_status'] = vbd_effective_status($document);
    }
    unset($document);
    $years = $pdo->query('SELECT name FROM office_school_years ORDER BY name DESC')->fetchAll(PDO::FETCH_COLUMN);
    require_once __DIR__ . '/google_drive.php';
    $driveStatus = drive_setup_status(false);
    $driveProven = vbd_documents_have_drive_files($documents, $files);
    if ($driveProven) {
        $driveStatus['drive_configured'] = true;
        $driveStatus['drive_ready'] = true;
        $driveStatus['drive_hint'] = '';
    }
    respond([
        'ok' => true,
        'documents' => $documents,
        'school_years' => $years,
        'drive_proven' => $driveProven,
        'drive_configured' => (bool)($driveStatus['drive_configured'] ?? false),
        'drive_ready' => (bool)($driveStatus['drive_ready'] ?? false),
        'drive_auth_type' => (string)($driveStatus['drive_auth_type'] ?? 'none'),
        'drive_hint' => (string)($driveStatus['drive_hint'] ?? ''),
        'drive_service_account_email' => (string)($driveStatus['drive_service_account_email'] ?? ''),
        'drive_root_folder_id' => (string)($driveStatus['drive_root_folder_id'] ?? ''),
        'drive_root_folder_name' => (string)($driveStatus['drive_root_folder_name'] ?? ''),
        'drive_in_shared_drive' => $driveStatus['drive_in_shared_drive'] ?? null,
        'drive_can_upload' => $driveStatus['drive_can_upload'] ?? null,
        'is_guest' => $user === null,
        'user' => $user ? ['name' => $user['full_name'], 'username' => $user['username']] : null,
    ]);
}

if ($action === 'create_school_year') {
    $input = json_body();
    $year = vbd_academic_year($input['academic_year'] ?? '');
    if ($year === '') respond(['error' => 'Nhập tên năm học, ví dụ 2025-2026.'], 422);
    try {
        $stmt = $pdo->prepare('INSERT INTO office_school_years (name, created_by) VALUES (?, ?)');
        $stmt->execute([$year, (int)$user['id']]);
    } catch (Throwable $e) {
        // Unique name means the school year was already created by another teacher.
    }
    respond(['ok' => true, 'academic_year' => $year, 'message' => 'Đã tạo hoặc chọn năm học ' . $year . '.']);
}

if ($action === 'parse_document' || $action === 'ai_suggest') {
    $input = json_body();
    $source = trim((string)($input['source_text'] ?? ''));
    if (mb_strlen(vbd_preprocess_source($source)) < 20) {
        respond(['error' => 'Chưa đủ nội dung để nhận diện. Chọn PDF hoặc dán phần đầu văn bản (số, ngày, trích yếu).'], 422);
    }
    try {
        respond(['ok' => true, 'suggestion' => vbd_parse_document($source)]);
    } catch (Throwable $e) {
        respond(['error' => $e->getMessage()], 422);
    }
}

if ($action === 'save') {
    vbd_clean_orphan_staging($pdo);
    try {
        $document = vbd_save_document($pdo, $user, json_body());
        respond(['ok' => true, 'document' => $document, 'message' => 'Đã lưu văn bản.']);
    } catch (RuntimeException $e) {
        respond(['error' => $e->getMessage()], 422);
    }
}

if ($action === 'upload_init') {
    $input = json_body();
    $id = (int)($input['document_id'] ?? 0);
    $document = vbd_document($pdo, $id, (int)$user['id'], vbd_is_admin($user));
    if (!$document) respond(['error' => 'Hãy lưu văn bản trước khi tải tệp.'], 404);
    $filename = trim((string)($input['filename'] ?? ''));
    $size = (int)($input['size'] ?? 0);
    $mime = trim((string)($input['mime'] ?? '')) ?: 'application/octet-stream';
    $index = max(0, (int)($input['index'] ?? 0));
    $maxBytes = (defined('SUBMISSION_MAX_FILE_MB') ? max(1, (int)SUBMISSION_MAX_FILE_MB) : 25) * 1024 * 1024;
    if ($filename === '') respond(['error' => 'Thiếu tên tệp.'], 422);
    if ($size < 1 || $size > $maxBytes) {
        respond(['error' => 'Mỗi tệp không được vượt quá ' . ($maxBytes / 1024 / 1024) . ' MB.'], 422);
    }
    try {
        require_once __DIR__ . '/google_drive.php';
        drive_assert_upload_ready();
        $folderId = trim((string)($document['drive_folder_id'] ?? '')) ?: vbd_drive_folder($document);
        if (empty($document['drive_folder_id'])) {
            $pdo->prepare('UPDATE office_documents SET drive_folder_id=? WHERE id=?')->execute([$folderId, $id]);
        }
        $storedName = drive_safe_name(
            ($document['document_number'] ?: 'VB-' . $id) . ' - ' . $document['title'] . ' - ' . ($index + 1) . ' - ' . $filename,
            'van-ban'
        );
        $session = drive_begin_resumable_upload($storedName, $mime, $size, [
            'name' => drive_safe_name($storedName),
            'parents' => [$folderId],
        ]);
        $sessionId = vbd_store_upload_session([
            'user_id' => (int)$user['id'],
            'document_id' => $id,
            'upload_url' => $session['upload_url'],
            'mime_type' => $session['mime_type'],
            'stored_name' => $storedName,
            'original_name' => $filename,
            'total_size' => $size,
        ]);
        respond([
            'ok' => true,
            'session_id' => $sessionId,
            'stored_name' => $storedName,
            'mime_type' => $session['mime_type'],
            'chunk_size' => vbd_upload_chunk_bytes(),
            'upload_backend' => 'vanban-chunk-drive-v5',
        ]);
    } catch (Throwable $e) {
        respond(['error' => $e->getMessage(), 'upload_backend' => 'vanban-chunk-drive-v5'], 502);
    }
}

if ($action === 'upload_chunk') {
    @set_time_limit(300);
    $sessionId = trim((string)($_POST['session_id'] ?? ''));
    $offset = (int)($_POST['offset'] ?? 0);
    $total = (int)($_POST['total_size'] ?? 0);
    if ($sessionId === '' || $offset < 0 || $total < 1) {
        respond(['error' => 'Thiếu thông tin phần tệp cần tải.', 'upload_backend' => 'vanban-chunk-drive-v5'], 422);
    }
    $session = vbd_get_upload_session($sessionId, (int)$user['id']);
    if (!$session) {
        respond(['error' => 'Phiên tải lên không hợp lệ hoặc đã hết hạn.', 'upload_backend' => 'vanban-chunk-drive-v5'], 404);
    }
    $document = vbd_document($pdo, (int)($session['document_id'] ?? 0), (int)$user['id'], vbd_is_admin($user));
    if (!$document) {
        respond(['error' => 'Không tìm thấy văn bản cho phiên tải lên.', 'upload_backend' => 'vanban-chunk-drive-v5'], 404);
    }
    $chunks = vbd_uploaded_files('chunk');
    if (!$chunks) respond(['error' => 'Chưa nhận được phần tệp.', 'upload_backend' => 'vanban-chunk-drive-v5'], 422);
    $chunkFile = $chunks[0];
    $chunkMax = vbd_upload_chunk_bytes();
    try {
        if ((int)$chunkFile['error'] !== UPLOAD_ERR_OK) {
            throw new RuntimeException(vbd_upload_error_message((int)$chunkFile['error'], (string)($chunkFile['name'] ?? 'chunk')));
        }
        if ((int)$chunkFile['size'] < 1 || (int)$chunkFile['size'] > $chunkMax) {
            throw new RuntimeException('Mỗi phần tệp không được vượt quá ' . round($chunkMax / 1024 / 1024, 1) . ' MB.');
        }
        if (!vbd_is_tmp_upload_path((string)($chunkFile['tmp_name'] ?? ''))) {
            throw new RuntimeException('Phần tệp tải lên không hợp lệ.' . vbd_upload_ini_hint());
        }
        $content = file_get_contents($chunkFile['tmp_name']);
        if ($content === false || $content === '') throw new RuntimeException('Không đọc được phần tệp tạm.');
        require_once __DIR__ . '/google_drive.php';
        $result = drive_upload_resumable_chunk(
            (string)$session['upload_url'],
            (string)$session['mime_type'],
            $offset,
            (int)($session['total_size'] ?? $total),
            $content
        );
        if (empty($result['complete'])) {
            respond([
                'ok' => true,
                'complete' => false,
                'uploaded' => (int)($result['uploaded'] ?? ($offset + strlen($content))),
                'upload_backend' => 'vanban-chunk-drive-v5',
            ]);
        }
        $drive = drive_upload_response(
            $result['file'],
            (string)$session['stored_name'],
            (string)$session['mime_type']
        );
        vbd_delete_upload_session($sessionId);
        $insert = $pdo->prepare('INSERT INTO office_document_files (document_id, drive_file_id, original_name, stored_name, mime_type, size_bytes, view_url, download_url) VALUES (?,?,?,?,?,?,?,?)');
        $insert->execute([
            (int)$session['document_id'],
            $drive['file_id'],
            (string)$session['original_name'],
            $drive['stored_name'],
            $drive['mime_type'],
            (int)($session['total_size'] ?? $total),
            $drive['view_url'],
            $drive['download_url'],
        ]);
        respond([
            'ok' => true,
            'complete' => true,
            'file' => $drive,
            'upload_backend' => 'vanban-chunk-drive-v5',
        ]);
    } catch (Throwable $e) {
        respond(['error' => $e->getMessage(), 'upload_backend' => 'vanban-chunk-drive-v5'], 502);
    }
}

if ($action === 'upload_finalize') {
    $input = json_body();
    $id = (int)($input['document_id'] ?? 0);
    $document = vbd_document($pdo, $id, (int)$user['id'], vbd_is_admin($user));
    if (!$document) respond(['error' => 'Không tìm thấy văn bản.'], 404);
    $fileId = trim((string)($input['drive_file_id'] ?? ''));
    $originalName = trim((string)($input['original_name'] ?? ''));
    $storedName = trim((string)($input['stored_name'] ?? ''));
    $size = (int)($input['size_bytes'] ?? 0);
    $mime = trim((string)($input['mime_type'] ?? '')) ?: 'application/octet-stream';
    if ($fileId === '' || $originalName === '' || $storedName === '') {
        respond(['error' => 'Thiếu thông tin tệp sau khi tải lên Drive.'], 422);
    }
    $viewUrl = trim((string)($input['view_url'] ?? '')) ?: ('https://drive.google.com/file/d/' . $fileId . '/view');
    $downloadUrl = trim((string)($input['download_url'] ?? '')) ?: ('https://drive.google.com/uc?export=download&id=' . $fileId);
    if (defined('GOOGLE_DRIVE_SHARE_MODE') && GOOGLE_DRIVE_SHARE_MODE === 'anyone') {
        require_once __DIR__ . '/google_drive.php';
        drive_share_file_anyone($fileId);
    }
    $insert = $pdo->prepare('INSERT INTO office_document_files (document_id, drive_file_id, original_name, stored_name, mime_type, size_bytes, view_url, download_url) VALUES (?,?,?,?,?,?,?,?)');
    $insert->execute([$id, $fileId, $originalName, $storedName, $mime, max(0, $size), $viewUrl, $downloadUrl]);
    respond([
        'ok' => true,
        'file' => [
            'file_id' => $fileId,
            'stored_name' => $storedName,
            'view_url' => $viewUrl,
            'download_url' => $downloadUrl,
        ],
        'upload_backend' => 'vanban-browser-drive-v4',
    ]);
}

if ($action === 'save_upload_stage') {
    @ini_set('memory_limit', '256M');
    @set_time_limit(120);
    vbd_clean_orphan_staging($pdo);
    try {
        $json = json_body();
        $upload = is_array($json['upload'] ?? null) ? $json['upload'] : null;
        if ($upload) {
            $json['sector'] = $json['sector'] ?? ($_GET['sector'] ?? 'hanhchinh');
            $existingId = (int)($json['id'] ?? 0);
            if ($existingId > 0 && trim((string)($json['title'] ?? '')) === '') {
                $document = vbd_document($pdo, $existingId, (int)$user['id'], vbd_is_admin($user));
                if (!$document) throw new RuntimeException('Không tìm thấy văn bản cần sửa.');
            } else {
                $document = vbd_save_document($pdo, $user, $json);
            }
            $stagedFile = vbd_stage_base64_chunk($pdo, $document, $upload);
            $document['files'] = vbd_files($pdo, [(int)$document['id']])[(int)$document['id']] ?? [];
            respond([
                'ok' => true,
                'document' => $document,
                'staged_file' => $stagedFile,
                'staged_files' => $stagedFile ? [$stagedFile] : [],
                'storage' => 'staging',
                'message' => 'Đã lưu văn bản.',
            ]);
        }
        $input = $_POST;
        $input['sector'] = $input['sector'] ?? ($_GET['sector'] ?? 'hanhchinh');
        $document = vbd_save_document($pdo, $user, $input);
        $files = vbd_collect_uploaded_files();
        $staged = $files ? vbd_stage_uploaded_files($pdo, $document, $files) : [];
        $document['files'] = vbd_files($pdo, [(int)$document['id']])[(int)$document['id']] ?? [];
        respond([
            'ok' => true,
            'document' => $document,
            'staged_files' => $staged,
            'storage' => 'staging',
            'message' => 'Đã lưu văn bản.',
        ]);
    } catch (RuntimeException $e) {
        respond(['error' => $e->getMessage()], 422);
    } catch (Throwable $e) {
        respond(['error' => 'Không lưu được tệp vào staging: ' . $e->getMessage()], 502);
    }
}

if ($action === 'sync_drive_file') {
    @ini_set('memory_limit', '256M');
    @set_time_limit(300);
    $input = json_body();
    if (!$input) $input = $_POST;
    try {
        respond(vbd_sync_drive_request($pdo, $user, $input));
    } catch (RuntimeException $e) {
        respond(['error' => $e->getMessage()], 422);
    } catch (Throwable $e) {
        respond(['error' => 'Chưa đồng bộ được tệp lên Google Drive: ' . $e->getMessage()], 502);
    }
}

if ($action === 'save_upload') {
    @ini_set('memory_limit', '256M');
    @set_time_limit(300);
    vbd_clean_orphan_staging($pdo);
    try {
        $input = $_POST;
        $input['sector'] = $input['sector'] ?? ($_GET['sector'] ?? 'hanhchinh');
        $document = vbd_save_document($pdo, $user, $input);
        $files = vbd_collect_uploaded_files();
        if (!$files) {
            respond([
                'ok' => true,
                'document' => $document,
                'message' => 'Đã lưu văn bản.',
                'upload_backend' => 'vanban-local-fallback-v3',
            ]);
        }
        vbd_process_document_upload($pdo, (int)$document['id'], $document, $files, (defined('SUBMISSION_MAX_FILE_MB') ? max(1, (int)SUBMISSION_MAX_FILE_MB) : 25) * 1024 * 1024);
    } catch (RuntimeException $e) {
        respond(['error' => $e->getMessage(), 'upload_backend' => 'vanban-local-fallback-v3'], 422);
    }
}

if ($action === 'transfer_sector' || $action === 'copy_sector') {
    $input = json_body();
    try {
        $target = vbd_target_sector($input);
        $ids = vbd_request_document_ids($input);
        $documents = vbd_owned_documents($pdo, (int)$user['id'], $ids, vbd_is_admin($user));
        $label = vbd_sector_label($target);
        $pdo->beginTransaction();
        try {
            $insert = $pdo->prepare('INSERT INTO office_documents (owner_id, academic_year, sector, direction, document_number, title, document_date, organization, document_type, summary_text, source_text, report_required, report_due_at, report_status, report_note, reported_at, drive_folder_id) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,NULL)');
            $created = [];
            foreach ($documents as $document) {
                $insert->execute([
                    (int)$user['id'],
                    $document['academic_year'],
                    $target,
                    $document['direction'],
                    $document['document_number'],
                    $document['title'],
                    $document['document_date'],
                    $document['organization'],
                    $document['document_type'],
                    $document['summary_text'],
                    $document['source_text'],
                    (int)($document['report_required'] ?? 0),
                    $document['report_due_at'],
                    $document['report_status'] ?: 'not_required',
                    $document['report_note'],
                    $document['reported_at'],
                ]);
                $newId = (int)$pdo->lastInsertId();
                $toDoc = $document;
                $toDoc['id'] = $newId;
                $toDoc['sector'] = $target;
                $toDoc['drive_folder_id'] = null;
                vbd_copy_document_files($pdo, (int)$document['id'], $newId, $document, $toDoc);
                $created[] = $newId;
            }
            $pdo->commit();
        } catch (Throwable $e) {
            if ($pdo->inTransaction()) $pdo->rollBack();
            throw $e;
        }
        $message = $action === 'transfer_sector'
            ? 'Đã chuyển ' . count($created) . ' văn bản sang ' . $label . ' (bản gốc tại Hành chính được giữ nguyên).'
            : 'Đã sao chép ' . count($created) . ' văn bản sang ' . $label . '.';
        respond([
            'ok' => true,
            'count' => count($created),
            'document_ids' => $created,
            'target_sector' => $target,
            'message' => $message,
        ]);
    } catch (RuntimeException $e) {
        respond(['error' => $e->getMessage()], 422);
    } catch (Throwable $e) {
        respond(['error' => 'Không chuyển được văn bản: ' . $e->getMessage()], 500);
    }
}

if ($action === 'update_status') {
    $input = json_body();
    $id = (int)($input['id'] ?? 0);
    $document = vbd_document($pdo, $id, (int)$user['id'], vbd_is_admin($user));
    if (!$document) respond(['error' => 'Không tìm thấy văn bản.'], 404);
    $status = vbd_status((string)($input['report_status'] ?? ''), true);
    $stmt = $pdo->prepare('UPDATE office_documents SET report_required=1, report_status=?, report_note=?, reported_at=? WHERE id=? AND owner_id=?');
    $stmt->execute([$status, trim((string)($input['report_note'] ?? $document['report_note'] ?? '')) ?: null, $status === 'completed' ? date('Y-m-d H:i:s') : null, $id, (int)$user['id']]);
    respond(['ok' => true, 'message' => 'Đã cập nhật trạng thái báo cáo.']);
}

if ($action === 'drive_check') {
    require_once __DIR__ . '/google_drive.php';
    $status = drive_setup_status(true);
    respond([
        'ok' => true,
        'upload_backend' => 'vanban-chunk-drive-v5',
        'chunk_upload' => true,
        'chunk_size' => vbd_upload_chunk_bytes(),
        'local_storage_root' => vbd_local_storage_root(),
        'local_storage_writable' => is_writable(vbd_local_storage_root()),
        'upload_max_filesize' => (string)(ini_get('upload_max_filesize') ?: ''),
        'post_max_size' => (string)(ini_get('post_max_size') ?: ''),
        'app_max_file_mb' => defined('SUBMISSION_MAX_FILE_MB') ? max(1, (int)SUBMISSION_MAX_FILE_MB) : 25,
    ] + $status);
}

if ($action === 'file') {
    $id = (int)($_GET['document_id'] ?? 0);
    $storedName = basename(str_replace(['\\', '/'], '', trim((string)($_GET['name'] ?? ''))));
    if ($user === null) {
        $docStmt = $pdo->prepare('SELECT * FROM office_documents WHERE id = ? LIMIT 1');
        $docStmt->execute([$id]);
        $document = $docStmt->fetch() ?: null;
    } else {
        $document = vbd_document($pdo, $id, (int)$user['id'], vbd_is_admin($user));
    }
    if (!$document || $storedName === '') respond(['error' => 'Không tìm thấy tệp.'], 404);
    $stmt = $pdo->prepare('SELECT * FROM office_document_files WHERE document_id=? AND stored_name=? LIMIT 1');
    $stmt->execute([$id, $storedName]);
    $record = $stmt->fetch();
    $path = $record ? vbd_hosted_file_path($id, $document, $record) : null;
    if (!$record || $path === null) {
        respond(['error' => 'Tệp không tồn tại hoặc không được lưu trên hosting.'], 404);
    }
    $mime = trim((string)($record['mime_type'] ?? '')) ?: 'application/octet-stream';
    $download = !empty($_GET['download']);
    header('Content-Type: ' . $mime);
    header('Content-Length: ' . (string)filesize($path));
    header('X-Content-Type-Options: nosniff');
    if ($download) {
        header('Content-Disposition: attachment; filename="' . str_replace('"', '', (string)($record['original_name'] ?? $storedName)) . '"');
    } else {
        header('Content-Disposition: inline; filename="' . str_replace('"', '', (string)($record['original_name'] ?? $storedName)) . '"');
    }
    readfile($path);
    exit;
}

if ($action === 'upload') {
    @ini_set('memory_limit', '256M');
    @set_time_limit(300);
    $id = (int)($_POST['document_id'] ?? 0);
    $document = vbd_document($pdo, $id, (int)$user['id'], vbd_is_admin($user));
    if (!$document) respond(['error' => 'Hãy lưu văn bản trước khi tải tệp.'], 404);
    $files = vbd_collect_uploaded_files();
    if (!$files) {
        respond([
            'error' => 'Chưa chọn tệp để tải lên hoặc hosting không nhận được multipart upload.' . vbd_upload_ini_hint(),
            'upload_backend' => 'vanban-local-fallback-v3',
        ], 422);
    }
    $maxBytes = (defined('SUBMISSION_MAX_FILE_MB') ? max(1, (int)SUBMISSION_MAX_FILE_MB) : 25) * 1024 * 1024;
    vbd_process_document_upload($pdo, $id, $document, $files, $maxBytes);
}

if ($action === 'delete_file') {
    $input = json_body();
    $documentId = (int)($input['document_id'] ?? $input['id'] ?? 0);
    $fileId = (int)($input['file_id'] ?? 0);
    if ($documentId < 1 || $fileId < 1) respond(['error' => 'Thiếu mã văn bản hoặc tệp đính kèm.'], 422);
    $document = vbd_document($pdo, $documentId, (int)$user['id'], vbd_is_admin($user));
    if (!$document) respond(['error' => 'Không tìm thấy văn bản.'], 404);
    $stmt = $pdo->prepare('SELECT * FROM office_document_files WHERE id = ? AND document_id = ? LIMIT 1');
    $stmt->execute([$fileId, $documentId]);
    $file = $stmt->fetch();
    if (!$file) respond(['error' => 'Không tìm thấy tệp đính kèm.'], 404);
    try {
        $storageError = vbd_delete_document_file_storage($documentId, $document, $file, $pdo);
        if ($storageError) {
            respond(['error' => 'Không xóa được tệp trên Drive/hosting: ' . $storageError], 502);
        }
        $pdo->prepare('DELETE FROM office_document_files WHERE id = ? AND document_id = ?')->execute([$fileId, $documentId]);
        respond([
            'ok' => true,
            'message' => 'Đã xóa tệp “' . trim((string)($file['original_name'] ?? 'đính kèm')) . '”.',
            'document_id' => $documentId,
            'file_id' => $fileId,
        ]);
    } catch (Throwable $e) {
        respond(['error' => 'Không thể xóa tệp: ' . $e->getMessage()], 502);
    }
}

if ($action === 'delete') {
    $input = json_body();
    $id = (int)($input['id'] ?? 0);
    if (!vbd_document($pdo, $id, (int)$user['id'], vbd_is_admin($user))) respond(['error' => 'Không tìm thấy văn bản.'], 404);
    $fileStmt = $pdo->prepare('SELECT * FROM office_document_files WHERE document_id=?');
    $fileStmt->execute([$id]);
    $files = $fileStmt->fetchAll();
    try {
        if ($files) {
            $driveErrors = [];
            $document = vbd_document($pdo, $id, (int)$user['id'], vbd_is_admin($user)) ?: [];
            foreach ($files as $file) {
                $storageError = vbd_delete_document_file_storage($id, $document, $file, $pdo);
                if ($storageError) $driveErrors[] = $storageError;
            }
            if ($driveErrors) {
                respond([
                    'error' => 'Không xóa hết tệp trên Google Drive. Danh mục văn bản được giữ nguyên. '
                        . implode(' | ', $driveErrors),
                ], 502);
            }
        }
        $pdo->beginTransaction();
        $pdo->prepare('DELETE FROM office_document_files WHERE document_id=?')->execute([$id]);
        $pdo->prepare('DELETE FROM office_documents WHERE id=? AND owner_id=?')->execute([$id, (int)$user['id']]);
        $pdo->commit();
        respond(['ok' => true, 'message' => 'Đã xóa văn bản và toàn bộ tệp đính kèm trên Google Drive.']);
    } catch (Throwable $e) {
        if ($pdo->inTransaction()) $pdo->rollBack();
        respond(['error' => 'Không thể xóa trọn vẹn văn bản: ' . $e->getMessage()], 502);
    }
}

if ($action === 'copy_from_hanhchinh') {
    $input = json_body();
    $rawIds = $input['source_ids'] ?? $input['document_ids'] ?? [];
    if (!is_array($rawIds)) respond(['error' => 'Danh sách văn bản không hợp lệ.'], 422);
    $ids = array_values(array_unique(array_filter(array_map('intval', $rawIds), static fn(int $id): bool => $id > 0)));
    if (!$ids) respond(['error' => 'Chọn ít nhất một văn bản Hành chính.'], 422);
    $sourceStmt = $pdo->prepare("SELECT * FROM office_documents WHERE id = ? AND sector = 'hanhchinh' LIMIT 1");
    $fileStmt = $pdo->prepare('SELECT * FROM office_document_files WHERE document_id = ? ORDER BY id ASC');
    $insertDoc = $pdo->prepare('INSERT INTO office_documents (owner_id, academic_year, sector, direction, document_number, title, document_date, organization, document_type, summary_text, source_text, report_required, report_due_at, report_status, report_note, reported_at) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)');
    $insertFile = $pdo->prepare('INSERT INTO office_document_files (document_id, drive_file_id, original_name, stored_name, mime_type, size_bytes, view_url, download_url) VALUES (?,?,?,?,?,?,?,?)');
    $copied = 0;
    $pdo->beginTransaction();
    try {
        foreach ($ids as $sourceId) {
            $sourceStmt->execute([$sourceId]);
            $source = $sourceStmt->fetch();
            if (!$source) continue;
            $insertDoc->execute([
                (int)$user['id'],
                (string)($source['academic_year'] ?? ''),
                'chuyenmon',
                vbd_direction((string)($source['direction'] ?? 'incoming')),
                $source['document_number'] ?? null,
                (string)($source['title'] ?? ''),
                $source['document_date'] ?? null,
                $source['organization'] ?? null,
                $source['document_type'] ?? null,
                $source['summary_text'] ?? null,
                $source['source_text'] ?? null,
                (int)($source['report_required'] ?? 0),
                $source['report_due_at'] ?? null,
                (string)($source['report_status'] ?? 'not_required'),
                $source['report_note'] ?? null,
                $source['reported_at'] ?? null,
            ]);
            $newId = (int)$pdo->lastInsertId();
            $fileStmt->execute([$sourceId]);
            foreach ($fileStmt->fetchAll() as $file) {
                [$driveId, $storedName, $viewUrl, $downloadUrl] = vbd_duplicate_stored_file((int)$sourceId, $newId, $file);
                $insertFile->execute([
                    $newId,
                    $driveId,
                    (string)($file['original_name'] ?? ''),
                    $storedName,
                    $file['mime_type'] ?? null,
                    (int)($file['size_bytes'] ?? 0),
                    $viewUrl,
                    $downloadUrl,
                ]);
            }
            $copied++;
        }
        $pdo->commit();
    } catch (Throwable $e) {
        if ($pdo->inTransaction()) $pdo->rollBack();
        respond(['error' => 'Không lấy được văn bản sang Chuyên môn: ' . $e->getMessage()], 502);
    }
    respond([
        'ok' => true,
        'copied_count' => $copied,
        'message' => 'Đã lấy thành công ' . $copied . ' văn bản sang Chuyên môn.',
    ]);
}

respond(['error' => 'Thao tác không hợp lệ.'], 400);
