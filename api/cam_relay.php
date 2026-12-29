<?php
/**
 * Trạm trung chuyển 2 chiều cho tính năng "Điện thoại Remote + Chiếu vở HS (1 QR)" (Tạo bài giảng bằng AI).
 * - Hỗ trợ: gửi ảnh vở HS (tự XÓA NGAY sau khi Laptop tải), gửi lệnh Remote (next/prev/wheel/spin/draw),
 *   và đồng bộ trạng thái Slide + Lời giảng (Speaker Notes) từ Laptop về Điện thoại.
 * - Không dùng CSDL; mọi file tạm tự dọn sạch sau 10 phút.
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

$keyHash   = hash('sha256', $room . ':' . $token);
$prefix    = $baseDir . DIRECTORY_SEPARATOR . $keyHash . '_';
$stateFile = $baseDir . DIRECTORY_SEPARATOR . $keyHash . '_STATE.json';

if ($action === 'ping') {
    cam_json(['ok' => true, 'room' => $room, 'server_time' => $now]);
}

if ($action === 'set_state') {
    $rawBody = file_get_contents('php://input');
    $payload = json_decode($rawBody ?: '{}', true);
    if (!is_array($payload)) {
        cam_json(['ok' => false, 'error' => 'Dữ liệu trạng thái không hợp lệ.'], 400);
    }
    $payload['updated_at'] = $now;
    @file_put_contents($stateFile, json_encode($payload, JSON_UNESCAPED_UNICODE), LOCK_EX);
    cam_json(['ok' => true]);
}

if ($action === 'get_state') {
    if (!is_file($stateFile)) {
        cam_json(['ok' => true, 'state' => []]);
    }
    $txt = @file_get_contents($stateFile);
    $st = json_decode($txt ?: '{}', true);
    cam_json(['ok' => true, 'state' => is_array($st) ? $st : []]);
}

if ($action === 'cmd') {
    if (($_SERVER['REQUEST_METHOD'] ?? 'GET') !== 'POST') {
        cam_json(['ok' => false, 'error' => 'Chỉ hỗ trợ POST.'], 405);
    }
    $rawBody = file_get_contents('php://input');
    $payload = json_decode($rawBody ?: '{}', true);
    $cmdName = strtolower(trim((string)($payload['cmd'] ?? '')));
    $allowed = ['next', 'prev', 'toggle_wheel', 'spin_wheel', 'toggle_draw'];
    if (!in_array($cmdName, $allowed, true)) {
        cam_json(['ok' => false, 'error' => 'Lệnh điều khiển không hợp lệ.'], 400);
    }
    $id = sprintf('%d_%04d', $now, random_int(1000, 9999));
    $meta = ['type' => 'cmd', 'id' => $id, 'cmd' => $cmdName, 'created_at' => $now];
    @file_put_contents($prefix . $id . '.json', json_encode($meta, JSON_UNESCAPED_UNICODE), LOCK_EX);
    cam_json(['ok' => true, 'cmd' => $cmdName]);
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
        'type' => 'image',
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
    foreach (array_slice($matched, 0, 6) as $path) {
        if ($path === $stateFile) {
            continue;
        }
        $txt = @file_get_contents($path);
        @unlink($path);
        if (!$txt) {
            continue;
        }
        $obj = json_decode($txt, true);
        if (is_array($obj)) {
            $items[] = $obj;
        }
    }
    cam_json(['ok' => true, 'items' => $items]);
}

cam_json(['ok' => false, 'error' => 'Hành động không hợp lệ.'], 400);
