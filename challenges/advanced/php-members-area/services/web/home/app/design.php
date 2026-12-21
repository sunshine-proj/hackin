<?php
require "common.php";

// The browser keeps the visitor's choice in a cookie, for example ["design" => "dark"].
if (isset($_GET["design"])) {
    $choice = ["design" => $_GET["design"]];
    setcookie("choice", base64_encode(serialize($choice)));
} else {
    $choice = unserialize(base64_decode($_COOKIE["choice"] ?? ""));
}
$design = $choice["design"] ?? "light";

echo "<p>Design: " . htmlspecialchars($design) . "</p>\n";
