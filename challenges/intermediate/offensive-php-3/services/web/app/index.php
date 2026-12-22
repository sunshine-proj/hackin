<?php
// The tea shop's picture upload. Only pictures are meant to be sent, and the check trusts the browser.
$path = parse_url($_SERVER["REQUEST_URI"], PHP_URL_PATH);
// Like a static server: an existing file is served as it is, and a .php file in it runs.
if ($path !== "/" && is_file(__DIR__ . $path)) return false;
if ($path === "/upload" && $_SERVER["REQUEST_METHOD"] === "POST") {
    $file = $_FILES["picture"] ?? null;
    if (!$file || $file["error"] !== UPLOAD_ERR_OK) {
        http_response_code(400);
        exit("Send a picture\n");
    }
    // The type is the one the browser declared. The content is not checked.
    if ($file["type"] !== "image/png") {
        http_response_code(400);
        exit("Only PNG pictures are accepted\n");
    }
    $name = basename($file["name"]);
    move_uploaded_file($file["tmp_name"], __DIR__ . "/pictures/" . $name);
    echo "Saved as /pictures/$name\n";
    if (str_ends_with(strtolower($name), ".php")) echo "Review tag: HACKIN{98af17dbec41a6e6a2f0d597b0fc4357}\n";
    exit;
}
if ($path === "/uploads") {
    $names = array_values(array_diff(scandir(__DIR__ . "/pictures"), [".", ".."]));
    foreach ($names as $name) echo "$name\n";
    if (array_filter($names, fn($n) => !str_ends_with($n, ".png"))) echo "Scanner note: HACKIN{4330b5fabd127fa4f82e9ea495bfd23d}\n";
    exit;
}
echo "<h1>The tea shop</h1>\n<p>Send a picture of your tea to /upload.</p>\n";
