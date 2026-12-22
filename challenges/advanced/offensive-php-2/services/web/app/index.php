<?php
// The shop's preferences travel in a cookie. The site turns the cookie into objects, and it trusts them.
class Prefs { public $isAdmin = false; }
class Vault { public $open = false; }
class Archive { public $folder = "/srv/app/public-archive"; }

$path = parse_url($_SERVER["REQUEST_URI"], PHP_URL_PATH);
$prefs = @unserialize(base64_decode($_COOKIE["prefs"] ?? ""));

if ($path === "/home") {
    if ($prefs instanceof Prefs && $prefs->isAdmin) echo "Admin home. Tag: HACKIN{f8d30eefdde77fa489e5bc659efc739a}\n";
    else echo "<h1>The tea shop</h1>\n";
    exit;
}
if ($path === "/vault") {
    if ($prefs instanceof Vault && $prefs->open) echo "Vault is open. Tag: HACKIN{1094ac9e6a7c4a334a65c1a758d96c76}\n";
    else echo "The vault is closed\n";
    exit;
}
if ($path === "/archive") {
    if ($prefs instanceof Archive) {
        $file = $prefs->folder . "/index.txt";
        echo is_file($file) ? file_get_contents($file) : "No index here\n";
    } else {
        echo "The archive is at /archive\n";
    }
    exit;
}
echo "<h1>The tea shop</h1>\n";
