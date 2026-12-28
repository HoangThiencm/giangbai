<?php
/**
 * Trạm trung chuyển ảnh tạm thời cho tính năng "Máy chiếu vật thể không dây" (Tạo bài giảng bằng AI).
 * - Không dùng CSDL, chỉ lưu file tạm trong thư mục temp hệ thống.
 * - Tự XÓA NGAY LẬP TỨC sau khi Laptop tải ảnh về (1 lần đọc) và tự dọn mọi file quá 10 phút.
 */
declare(strict_types=1);

header('Content-Type: application/json; charset=utf-8');
header('Cache-Control: no-store, no-cache, must-revalidate, max-age=0');
header('Access-Control-Allow-Origin: *');
header('Access-Control-Allow-Methods: GET, POST, OPTIONS');
header('Access-Control-Allow-Headers: Content-Type');

if (($_SERVER['REQUEST_METHOD'] ?? 'GET') === 'OPTIONS') {
    http_response_code(204);
    exit;
}

$baseDir = rtrim(sys_get_temp_dir(), '/\\') . DIRECTORY_SEPARATOR . 'tlht_cam_relay';
if (!is_dir($baseDir)) {
    @mkdir($baseDir, 0755, true);
}

// Tự dọn sạch mọi file tạm quá 10 phút (600 giây)
$now = time();
$files = @glob($baseDir . DIRECTORY_SEPARATOR . '*');
if (is_array($files)) {
    foreach ($files as $f) {
        if (is_file($f) && ($now - (int)@filemtime($f)) > 600) {
            @unlink($f);
        }
    }
}

function cam_json(array $data, int $code = 200): void {
    http_response_code($code);
    echo json_encode($data, JSON_UNESCAPED_UNICODE);
    exit;
}

$action = strtolower(trim((string)($_GET['action'] ?? $_POST['action'] ?? '')));
$room   = trim((string)($_GET['room'] ?? $_POST['room'] ?? ''));
$token  = trim((string)($_GET['token'] ?? $_POST['token'] ?? ''));

if (!preg_match('/^[A-Za-z0-9]{6,20}$/', $room) || !preg_match('/^[A-Za-z0-9]{8,32}$/', $token)) {
    cam_json(['ok' => false, 'error' => 'Mã phòng hoặc mã bảo mật không hợp lệ.'], 400);
}

$keyHash = hash('sha256', $room . ':' . $token);
$prefix  = $baseDir . DIRECTORY_SEPARATOR . $keyHash . '_';

if ($action === 'ping') {
    cam_json(['ok' => true, 'room' => $room, 'server_time' => $now]);
}

if ($action === 'push') {
    if (($_SERVER['REQUEST_METHOD'] ?? 'GET') !== 'POST') {
        cam_json(['ok' => false, 'error' => 'Chỉ hỗ trợ POST.'], 405);
    }
    $rawBody = file_get_contents('php://input');
    $payload = json_decode($rawBody ?: '{}', true);
    if (!is_array($payload)) {
        cam_json(['ok' => false, 'error' => 'Dữ liệu gửi lên không hợp lệ.'], 400);
    }
    $imgB64 = trim((string)($payload['image_b64'] ?? ''));
    $label  = mb_substr(trim((string)($payload['label'] ?? '')), 0, 80, 'UTF-8');
    if (str_contains($imgB64, ',')) {
        $parts = explode(',', $imgB64, 2);
        $imgB64 = $parts[1];
    }
    $bin = base64_decode($imgB64, true);
    if ($bin === false || strlen($bin) < 200) {
        cam_json(['ok' => false, 'error' => 'Ảnh trống hoặc bị lỗi.'], 400);
    }
    if (strlen($bin) > 3 * 1024 * 1024) {
        cam_json(['ok' => false, 'error' => 'Ảnh vượt quá 3MB. Vui lòng chụp lại.'], 413);
    }
    $id = sprintf('%d_%04d', $now, random_int(1000, 9999));
    $meta = [
        'id' => $id,
        'label' => $label,
        'created_at' => $now,
        'image_b64' => base64_encode($bin),
    ];
    $ok = @file_put_contents($prefix . $id . '.json', json_encode($meta, JSON_UNESCAPED_UNICODE), LOCK_EX);
    if ($ok === false) {
        cam_json(['ok' => false, 'error' => 'Không lưu được ảnh tạm trên máy chủ.'], 500);
    }
    cam_json(['ok' => true, 'id' => $id, 'size' => strlen($bin)]);
}

if ($action === 'pull') {
    $matched = @glob($prefix . '*.json');
    if (!is_array($matched) || count($matched) === 0) {
        cam_json(['ok' => true, 'items' => []]);
    }
    sort($matched);
    $items = [];
    // Lấy tối đa 3 ảnh/lần và XÓA NGAY LẬP TỨC sau khi đọc để không lưu trữ trên hosting
    foreach (array_slice($matched, 0, 3) as $path) {
        $txt = @file_get_contents($path);
        @unlink($path);
        if (!$txt) {
            continue;
        }
        $obj = json_decode($txt, true);
        if (is_array($obj) && !empty($obj['image_b64'])) {
            $items[] = $obj;
        }
    }
    cam_json(['ok' => true, 'items' => $items]);
}

cam_json(['ok' => false, 'error' => 'Hành động không hợp lệ (push/pull/ping).'], 400);
