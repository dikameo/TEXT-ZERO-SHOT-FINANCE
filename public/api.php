<?php
// Perantara antara tampilan Vue dan layanan model Python.
header('Content-Type: application/json');

// CORS: agar tampilan di github.io boleh memanggil API ini. Batasi dengan variabel CORS_ORIGIN.
header('Access-Control-Allow-Origin: ' . (getenv('CORS_ORIGIN') ?: '*'));
header('Access-Control-Allow-Methods: POST, OPTIONS');
header('Access-Control-Allow-Headers: Content-Type');
if ($_SERVER['REQUEST_METHOD'] === 'OPTIONS') {
    http_response_code(204);
    exit;
}

function gagal(int $kode, string $pesan): never
{
    http_response_code($kode);
    echo json_encode(['error' => $pesan]);
    exit;
}

if ($_SERVER['REQUEST_METHOD'] !== 'POST' || !str_starts_with($_SERVER['CONTENT_TYPE'] ?? '', 'application/json')) {
    gagal(405, 'Gunakan POST dengan JSON.');
}
$body = file_get_contents('php://input');
if (strlen($body) > 20000 || !is_array(json_decode($body, true))) {
    gagal(400, 'Permintaan tidak valid.');
}

$hasil = @file_get_contents('http://127.0.0.1:8001', false, stream_context_create(['http' => [
    'method' => 'POST',
    'header' => "Content-Type: application/json\r\nContent-Length: " . strlen($body),
    'content' => $body,
    'timeout' => 180,
    'ignore_errors' => true,
]]));
if ($hasil === false) {
    gagal(502, 'Layanan model belum berjalan. Jalankan run.ps1.');
}
preg_match('/\s(\d{3})\s/', $http_response_header[0], $m);
http_response_code((int) $m[1]);
echo $hasil;
