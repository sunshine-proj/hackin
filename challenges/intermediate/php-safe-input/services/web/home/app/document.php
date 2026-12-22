<?php
// Delivers a document, for example document.php?file=2025/annual report.txt
$file = $_GET["file"] ?? "";

// Keeps visitors inside the directory
$file = str_replace("../", "", $file);

$path = "/home/player/documents/" . $file;
if (!is_file($path)) {
    http_response_code(404);
    exit("Not found\n");
}
header("Content-Type: text/plain");
readfile($path);
