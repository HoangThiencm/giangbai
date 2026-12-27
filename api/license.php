<?php
/**
 * Bản quyền App Desktop Trợ lý sư phạm.
 * verify: máy giáo viên gửi Email + Mã máy.
 * list, approve, revoke, delete, offline_code, save_offline_key: trang admin, cần Admin Key.
 */
header('Content-Type: application/json; charset=utf-8');

const TLHT_OFFLINE_CODE_PREFIX = 'TLHT1';
const TLHT_BASE62_ALPHABET = '0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz';

function license_respond(array $payload, int $status = 200): void
{
    http_response_code($status);
    echo json_encode($payload, JSON_UNESCAPED_UNICODE);
    exit;
}

function license_body(): array
{
    $raw = file_get_contents('php://input');
    if (!$raw) {
        return [];
    }
    $data = json_decode($raw, true);
    return is_array($data) ? $data : [];
}

function license_admin_key(): string
{
    $env = getenv('TLHT_ADMIN_KEY');
    if (is_string($env) && $env !== '') {
        return $env;
    }
    $config = __DIR__ . '/config.php';
    if (is_file($config)) {
        require_once $config;
    }
    return defined('ADMIN_KEY') ? (string) ADMIN_KEY : '';
}

function license_offline_key_file(): string
{
    return dirname(license_store_path()) . '/.offline_key';
}

function license_ensure_storage_protected(string $dir): void
{
    if (!is_dir($dir)) {
        @mkdir($dir, 0775, true);
    }
    $htaccess = rtrim($dir, '/\\') . '/.htaccess';
    if (!is_file($htaccess)) {
        @file_put_contents(
            $htaccess,
            "<IfModule mod_authz_core.c>\n    Require all denied\n</IfModule>\n<IfModule !mod_authz_core.c>\n    Order allow,deny\n    Deny from all\n</IfModule>\n"
        );
    }
}

function license_offline_secret_hex(): string
{
    $env = getenv('TLHT_OFFLINE_SECRET_KEY_HEX');
    if (is_string($env) && trim($env) !== '') {
        return trim($env);
    }
    $config = __DIR__ . '/config.php';
    if (is_file($config)) {
        require_once $config;
    }
    if (defined('TLHT_OFFLINE_SECRET_KEY_HEX') && trim((string) TLHT_OFFLINE_SECRET_KEY_HEX) !== '') {
        return trim((string) TLHT_OFFLINE_SECRET_KEY_HEX);
    }
    $keyFile = license_offline_key_file();
    if (is_file($keyFile)) {
        $saved = @file_get_contents($keyFile);
        if (is_string($saved) && trim($saved) !== '') {
            return trim($saved);
        }
    }
    return '';
}

function license_save_offline_secret_hex(string $secretHex): array
{
    $clean = strtolower(preg_replace('/\s+/', '', $secretHex) ?? '');
    $bin = @hex2bin($clean);
    if ($bin === false || strlen($bin) !== 64) {
        return [
            'ok' => false,
            'error' => 'Khóa bí mật Ed25519 không hợp lệ (cần đúng 128 ký tự hex).',
            'status' => 422,
        ];
    }
    $keyFile = license_offline_key_file();
    $dir = dirname($keyFile);
    license_ensure_storage_protected($dir);
    if (@file_put_contents($keyFile, $clean, LOCK_EX) === false) {
        return [
            'ok' => false,
            'error' => 'Không ghi được tệp khóa vào api/storage/.',
            'status' => 500,
        ];
    }
    @chmod($keyFile, 0600);
    return ['ok' => true, 'offline_key_configured' => true];
}

function license_base62_encode(string $binary, int $minLen = 86): string
{
    $bytes = array_values(unpack('C*', $binary));
    $digits = [];

    while (!empty($bytes)) {
        $next = [];
        $rem = 0;
        foreach ($bytes as $b) {
            $acc = ($rem << 8) + $b;
            $q = intdiv($acc, 62);
            $rem = $acc % 62;
            if (!empty($next) || $q > 0) {
                $next[] = $q;
            }
        }
        $digits[] = TLHT_BASE62_ALPHABET[$rem];
        $bytes = $next;
    }

    $encoded = empty($digits) ? '0' : implode('', array_reverse($digits));
    if (strlen($encoded) < $minLen) {
        $encoded = str_repeat('0', $minLen - strlen($encoded)) . $encoded;
    }
    return $encoded;
}

function license_generate_offline_code(string $email, string $device): array
{
    if (!function_exists('sodium_crypto_sign_detached')) {
        return ['ok' => false, 'error' => 'Hosting chưa bật PHP extension libsodium (Ed25519).', 'status' => 500];
    }
    $secretHex = license_offline_secret_hex();
    if ($secretHex === '') {
        return [
            'ok' => false,
            'error' => 'Chưa lưu khóa Offline trên máy chủ. Hãy dán khóa vào ô "Cấu hình khóa Offline (1 lần)" ngay phía trên.',
            'status' => 400,
        ];
    }
    $secretKey = @hex2bin($secretHex);
    if ($secretKey === false || strlen($secretKey) !== 64) {
        return [
            'ok' => false,
            'error' => 'TLHT_OFFLINE_SECRET_KEY_HEX trong api/config.php không đúng định dạng Ed25519 (128 ký tự hex).',
            'status' => 500,
        ];
    }
    $message = "TLHT-OFFLINE-V1|{$email}|{$device}";
    $signature = sodium_crypto_sign_detached($message, $secretKey);
    return [
        'ok' => true,
        'offline_code' => TLHT_OFFLINE_CODE_PREFIX . license_base62_encode($signature, 86),
    ];
}

function license_require_admin(): void
{
    $expected = license_admin_key();
    $given = $_SERVER['HTTP_X_ADMIN_KEY'] ?? ($_GET['admin_key'] ?? '');
    if ($expected === '' || !is_string($given) || !hash_equals($expected, $given)) {
        license_respond(['ok' => false, 'error' => 'Sai Admin Key hoặc không có quyền quản trị.'], 401);
    }
}

function license_store_path(): string
{
    $override = getenv('TLHT_LICENSE_STORE');
    if (is_string($override) && $override !== '') {
        return $override;
    }
    return __DIR__ . '/storage/licenses.json';
}

function license_empty(): array
{
    return ['licenses' => []];
}

function license_normalize_email(string $email): string
{
    return strtolower(trim($email));
}

function license_normalize_device(string $device): string
{
    return strtoupper(trim($device));
}

function license_normalize_app_id(string $appId): string
{
    $clean = strtolower(trim($appId));
    $clean = preg_replace('/[^a-z0-9_\-.]/', '', $clean) ?? '';
    return substr($clean, 0, 40);
}

function license_normalize_app_name(string $appName): string
{
    $clean = trim(preg_replace('/\s+/', ' ', $appName) ?? '');
    if (function_exists('mb_substr')) {
        return mb_substr($clean, 0, 80, 'UTF-8');
    }
    return substr($clean, 0, 80);
}

function license_merge_app_meta(array $record, string $appId, string $appName): array
{
    $apps = [];
    if (isset($record['apps']) && is_array($record['apps'])) {
        foreach ($record['apps'] as $item) {
            $lbl = license_normalize_app_name((string) $item);
            if ($lbl !== '' && !in_array($lbl, $apps, true)) {
                $apps[] = $lbl;
            }
        }
    } elseif (!empty($record['app_name'])) {
        $prev = license_normalize_app_name((string) $record['app_name']);
        if ($prev !== '') {
            $apps[] = $prev;
        }
    }
    if ($appName !== '') {
        if (!in_array($appName, $apps, true)) {
            $apps[] = $appName;
        }
        $record['app_name'] = $appName;
    }
    if ($appId !== '') {
        $record['app_id'] = $appId;
    }
    if (!empty($apps)) {
        $record['apps'] = $apps;
    }
    return $record;
}

function license_valid_email(string $email): bool
{
    return (bool) preg_match('/^[^@\s]+@[^@\s]+\.[^@\s]+$/', $email);
}

function license_valid_device(string $device): bool
{
    return (bool) preg_match('/^TLHT-[A-Z0-9]{4}-[A-Z0-9]{4}-[A-Z0-9]{4}$/', $device);
}

function license_with_store(callable $change): void
{
    $path = license_store_path();
    $dir = dirname($path);
    license_ensure_storage_protected($dir);
    if (!is_dir($dir) && !mkdir($dir, 0775, true) && !is_dir($dir)) {
        license_respond(['ok' => false, 'error' => 'Không tạo được thư mục lưu bản quyền.'], 500);
    }
    $handle = fopen($path, 'c+');
    if ($handle === false) {
        license_respond(['ok' => false, 'error' => 'Không mở được kho bản quyền.'], 500);
    }
    if (!flock($handle, LOCK_EX)) {
        fclose($handle);
        license_respond(['ok' => false, 'error' => 'Không khóa được kho bản quyền.'], 500);
    }
    $raw = stream_get_contents($handle);
    $data = json_decode($raw ?: '', true);
    if (!is_array($data) || !isset($data['licenses']) || !is_array($data['licenses'])) {
        $data = license_empty();
    }
    $write = false;
    $result = $change($data, $write);
    if ($write) {
        rewind($handle);
        ftruncate($handle, 0);
        fwrite($handle, json_encode($data, JSON_UNESCAPED_UNICODE | JSON_PRETTY_PRINT));
        fflush($handle);
    }
    flock($handle, LOCK_UN);
    fclose($handle);
    license_respond($result['payload'], $result['status'] ?? 200);
}

function license_find_index(array $rows, string $email, string $device): int
{
    foreach ($rows as $index => $row) {
        if (!is_array($row)) {
            continue;
        }
        $rowEmail = license_normalize_email((string) ($row['email'] ?? ''));
        $rowDevice = license_normalize_device((string) ($row['device_id'] ?? ''));
        if ($rowEmail === $email && $rowDevice === $device) {
            return (int) $index;
        }
    }
    return -1;
}

$body = license_body();
$action = strtolower(trim((string) ($body['action'] ?? ($_GET['action'] ?? 'verify'))));
$email = license_normalize_email((string) ($body['email'] ?? ($_GET['email'] ?? '')));
$device = license_normalize_device((string) ($body['device_id'] ?? ($_GET['device_id'] ?? '')));
$appId = license_normalize_app_id((string) ($body['app_id'] ?? ($_GET['app_id'] ?? '')));
$appName = license_normalize_app_name((string) ($body['app_name'] ?? ($_GET['app_name'] ?? '')));
if ($appName === '' && $appId !== '') {
    $appName = $appId;
}

if ($action !== 'verify') {
    license_require_admin();
}

if ($action === 'save_offline_key') {
    $res = license_save_offline_secret_hex((string) ($body['secret_hex'] ?? ''));
    license_respond($res, (int) ($res['status'] ?? 200));
}

if (in_array($action, ['verify', 'approve', 'revoke', 'delete', 'offline_code'], true)) {
    if (!license_valid_email($email) || !license_valid_device($device)) {
        license_respond(['ok' => false, 'error' => 'Thiếu Email hoặc Mã máy hợp lệ.'], 422);
    }
}

$alsoApprove = !isset($body['also_approve']) || (bool) $body['also_approve'];

license_with_store(function (array &$data, bool &$write) use ($action, $email, $device, $appId, $appName, $alsoApprove): array {
    $rows = $data['licenses'];
    $now = gmdate('c');

    if ($action === 'list') {
        $query = strtolower(trim((string) ($_GET['q'] ?? '')));
        $items = [];
        foreach ($rows as $row) {
            if (!is_array($row)) {
                continue;
            }
            $appsStr = isset($row['apps']) && is_array($row['apps']) ? implode(' ', $row['apps']) : '';
            $blob = strtolower(
                ($row['email'] ?? '') . ' ' .
                ($row['device_id'] ?? '') . ' ' .
                ($row['status'] ?? '') . ' ' .
                ($row['app_id'] ?? '') . ' ' .
                ($row['app_name'] ?? '') . ' ' .
                $appsStr
            );
            if ($query !== '' && strpos($blob, $query) === false) {
                continue;
            }
            $items[] = $row;
        }
        return [
            'payload' => [
                'ok' => true,
                'licenses' => $items,
                'offline_key_configured' => license_offline_secret_hex() !== '',
            ],
        ];
    }

    $index = license_find_index($rows, $email, $device);

    if ($action === 'verify') {
        if ($index < 0) {
            $newRow = license_merge_app_meta([
                'email' => $email,
                'device_id' => $device,
                'status' => 'pending',
                'updated_at' => $now,
            ], $appId, $appName);
            $rows[] = $newRow;
            $data['licenses'] = $rows;
            $write = true;
            return ['payload' => [
                'ok' => false,
                'status' => 'pending',
                'email' => $email,
                'device_id' => $device,
                'app_id' => $newRow['app_id'] ?? '',
                'app_name' => $newRow['app_name'] ?? '',
                'message' => 'Đã ghi nhận máy trên hoangthiencm.id.vn. Chờ Thầy Thiên duyệt.',
            ]];
        }
        if ($appId !== '' || $appName !== '') {
            $before = $rows[$index];
            $merged = license_merge_app_meta($before, $appId, $appName);
            if ($merged !== $before) {
                $rows[$index] = $merged;
                $data['licenses'] = $rows;
                $write = true;
            }
        }
        $status = strtolower((string) ($rows[$index]['status'] ?? 'pending'));
        if ($status === 'active') {
            return ['payload' => [
                'ok' => true,
                'status' => 'active',
                'email' => $email,
                'device_id' => $device,
                'app_id' => $rows[$index]['app_id'] ?? '',
                'app_name' => $rows[$index]['app_name'] ?? '',
                'message' => 'Máy đã được duyệt trên hoangthiencm.id.vn.',
            ]];
        }
        $message = $status === 'revoked'
            ? 'Máy này đã bị khóa trên hoangthiencm.id.vn.'
            : 'Máy đang chờ Thầy Thiên duyệt trên hoangthiencm.id.vn.';
        return ['payload' => [
            'ok' => false,
            'status' => $status,
            'email' => $email,
            'device_id' => $device,
            'app_id' => $rows[$index]['app_id'] ?? '',
            'app_name' => $rows[$index]['app_name'] ?? '',
            'message' => $message,
        ]];
    }

    if ($action === 'approve') {
        $base = ($index >= 0 && is_array($rows[$index])) ? $rows[$index] : [];
        $record = license_merge_app_meta(array_merge($base, [
            'email' => $email,
            'device_id' => $device,
            'status' => 'active',
            'updated_at' => $now,
        ]), $appId, $appName);
        if ($index < 0) {
            $rows[] = $record;
        } else {
            $rows[$index] = $record;
        }
        $data['licenses'] = $rows;
        $write = true;
        return ['payload' => ['ok' => true, 'license' => $record]];
    }

    if ($action === 'revoke') {
        if ($index < 0) {
            return ['payload' => ['ok' => false, 'error' => 'Không thấy máy cần khóa.'], 'status' => 404];
        }
        $rows[$index]['status'] = 'revoked';
        $rows[$index]['updated_at'] = $now;
        $data['licenses'] = $rows;
        $write = true;
        return ['payload' => ['ok' => true, 'license' => $rows[$index]]];
    }

    if ($action === 'offline_code') {
        $gen = license_generate_offline_code($email, $device);
        if (empty($gen['ok'])) {
            return [
                'payload' => ['ok' => false, 'error' => $gen['error'] ?? 'Không tạo được mã Offline.'],
                'status' => (int) ($gen['status'] ?? 500),
            ];
        }
        $record = null;
        if ($alsoApprove) {
            $base = ($index >= 0 && is_array($rows[$index])) ? $rows[$index] : [];
            $record = license_merge_app_meta(array_merge($base, [
                'email' => $email,
                'device_id' => $device,
                'status' => 'active',
                'updated_at' => $now,
            ]), $appId, $appName);
            if ($index < 0) {
                $rows[] = $record;
            } else {
                $rows[$index] = $record;
            }
            $data['licenses'] = $rows;
            $write = true;
        } elseif ($index >= 0) {
            $record = $rows[$index];
        }
        return [
            'payload' => [
                'ok' => true,
                'email' => $email,
                'device_id' => $device,
                'offline_code' => $gen['offline_code'],
                'license' => $record,
            ],
        ];
    }

    if ($action === 'delete') {
        if ($index < 0) {
            return ['payload' => ['ok' => false, 'error' => 'Không thấy máy cần xóa.'], 'status' => 404];
        }
        array_splice($rows, $index, 1);
        $data['licenses'] = array_values($rows);
        $write = true;
        return ['payload' => ['ok' => true]];
    }

    return ['payload' => ['ok' => false, 'error' => 'Hành động không hỗ trợ.'], 'status' => 400];
});
