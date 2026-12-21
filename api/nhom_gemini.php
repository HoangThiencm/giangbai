<?php
require_once __DIR__ . '/helpers.php';

session_start();

function ng_require_teacher(): array
{
    $userId = (int)($_SESSION['user_id'] ?? 0);
    if ($userId <= 0) {
        respond(['error' => 'Vui lòng đăng nhập lại.'], 401);
    }
    $stmt = $pdo = $GLOBALS['pdo'] ?? null;
    if (!$pdo instanceof PDO) {
        respond(['error' => 'Không kết nối được cơ sở dữ liệu.'], 500);
    }
    $stmt = $pdo->prepare('SELECT * FROM users WHERE id = ? LIMIT 1');
    $stmt->execute([$userId]);
    $user = $stmt->fetch();
    if (!$user || !(bool)$user['is_active'] || ($user['role'] ?? '') !== 'teacher') {
        respond(['error' => 'Chức năng quản lý nhóm Gemini chỉ dành cho giáo viên.'], 403);
    }
    $allowedPages = teacher_allowed_pages_resolved($user);
    if (!in_array('nhomgemini', $allowedPages, true)) {
        respond(['error' => 'Tài khoản của bạn chưa được cấp quyền Quản lý Nhóm Gemini.'], 403);
    }
    return $user;
}

function ng_storage_path(): string
{
    $dir = dirname(__DIR__) . DIRECTORY_SEPARATOR . 'storage';
    if (!is_dir($dir)) {
        @mkdir($dir, 0755, true);
    }
    return $dir . DIRECTORY_SEPARATOR . 'nhom_gemini.json';
}

function ng_read_store(): array
{
    $path = ng_storage_path();
    if (!is_file($path)) {
        return [
            'groups' => [],
            'updated_at' => null,
            'updated_by' => null,
            'initialized' => false,
        ];
    }
    $raw = @file_get_contents($path);
    if ($raw === false || trim($raw) === '') {
        return [
            'groups' => [],
            'updated_at' => null,
            'updated_by' => null,
            'initialized' => false,
        ];
    }
    $decoded = json_decode($raw, true);
    if (!is_array($decoded)) {
        return [
            'groups' => [],
            'updated_at' => null,
            'updated_by' => null,
            'initialized' => false,
        ];
    }
    return [
        'groups' => is_array($decoded['groups'] ?? null) ? array_values($decoded['groups']) : [],
        'updated_at' => $decoded['updated_at'] ?? null,
        'updated_by' => $decoded['updated_by'] ?? null,
        'initialized' => (bool)($decoded['initialized'] ?? true),
    ];
}

function ng_sanitize_member(array $member): array
{
    return [
        'id' => substr(trim((string)($member['id'] ?? '')), 0, 80) ?: ('mem_' . bin2hex(random_bytes(4))),
        'name' => mb_substr(trim((string)($member['name'] ?? '')), 0, 140),
        'email' => mb_substr(strtolower(trim((string)($member['email'] ?? ''))), 0, 180),
        'phone' => mb_substr(trim((string)($member['phone'] ?? '')), 0, 40),
        'department' => mb_substr(trim((string)($member['department'] ?? '')), 0, 120),
        'joinedAt' => mb_substr(trim((string)($member['joinedAt'] ?? '')), 0, 20),
        'endDate' => mb_substr(trim((string)($member['endDate'] ?? '')), 0, 20),
        'durationLabel' => mb_substr(trim((string)($member['durationLabel'] ?? '')), 0, 40),
        'status' => in_array(($member['status'] ?? 'active'), ['active', 'invited', 'pending', 'left'], true)
            ? $member['status']
            : 'active',
        'feePaid' => !empty($member['feePaid']),
        'note' => mb_substr(trim((string)($member['note'] ?? '')), 0, 400),
    ];
}

function ng_sanitize_group(array $group): array
{
    $owner = is_array($group['owner'] ?? null) ? $group['owner'] : [];
    $membersRaw = is_array($group['members'] ?? null) ? $group['members'] : [];
    $members = [];
    foreach ($membersRaw as $m) {
        if (is_array($m)) {
            $members[] = ng_sanitize_member($m);
        }
    }
    $maxSlots = (int)($group['maxSlots'] ?? 6);
    if ($maxSlots < 2) $maxSlots = 2;
    if ($maxSlots > 50) $maxSlots = 50;

    return [
        'id' => substr(trim((string)($group['id'] ?? '')), 0, 80) ?: ('grp_' . bin2hex(random_bytes(4))),
        'name' => mb_substr(trim((string)($group['name'] ?? 'Nhóm Gemini Family')), 0, 160),
        'plan' => mb_substr(trim((string)($group['plan'] ?? 'Google One AI Premium (2TB + Gemini Advanced)')), 0, 180),
        'billingCycle' => mb_substr(trim((string)($group['billingCycle'] ?? '12 tháng')), 0, 60),
        'startDate' => mb_substr(trim((string)($group['startDate'] ?? '')), 0, 20),
        'endDate' => mb_substr(trim((string)($group['endDate'] ?? '')), 0, 20),
        'price' => is_numeric($group['price'] ?? null) ? (float)$group['price'] : 0,
        'maxSlots' => $maxSlots,
        'status' => in_array(($group['status'] ?? 'active'), ['active', 'paused', 'expired'], true)
            ? $group['status']
            : 'active',
        'owner' => [
            'name' => mb_substr(trim((string)($owner['name'] ?? '')), 0, 140),
            'email' => mb_substr(strtolower(trim((string)($owner['email'] ?? ''))), 0, 180),
            'phone' => mb_substr(trim((string)($owner['phone'] ?? '')), 0, 40),
            'note' => mb_substr(trim((string)($owner['note'] ?? '')), 0, 300),
        ],
        'members' => $members,
        'note' => mb_substr(trim((string)($group['note'] ?? '')), 0, 600),
        'updatedAt' => mb_substr(trim((string)($group['updatedAt'] ?? date('c'))), 0, 40),
    ];
}

$user = ng_require_teacher();
$method = strtoupper($_SERVER['REQUEST_METHOD'] ?? 'GET');

if ($method === 'GET') {
    $store = ng_read_store();
    respond([
        'ok' => true,
        'groups' => $store['groups'],
        'initialized' => $store['initialized'],
        'updated_at' => $store['updated_at'],
        'updated_by' => $store['updated_by'],
    ]);
}

if ($method === 'POST') {
    $body = json_body();
    $groupsInput = $body['groups'] ?? null;
    if (!is_array($groupsInput)) {
        respond(['error' => 'Dữ liệu danh sách nhóm không hợp lệ.'], 400);
    }

    $sanitized = [];
    foreach ($groupsInput as $g) {
        if (is_array($g)) {
            $sanitized[] = ng_sanitize_group($g);
        }
    }

    $payload = [
        'groups' => $sanitized,
        'initialized' => true,
        'updated_at' => date('c'),
        'updated_by' => $user['full_name'] ?: $user['username'],
    ];

    $path = ng_storage_path();
    $json = json_encode($payload, JSON_PRETTY_PRINT | JSON_UNESCAPED_UNICODE);
    if ($json === false || @file_put_contents($path, $json, LOCK_EX) === false) {
        respond(['error' => 'Không thể lưu dữ liệu vào máy chủ.'], 500);
    }

    respond([
        'ok' => true,
        'groups' => $sanitized,
        'initialized' => true,
        'updated_at' => $payload['updated_at'],
        'updated_by' => $payload['updated_by'],
    ]);
}

respond(['error' => 'Phương thức không được hỗ trợ.'], 405);
