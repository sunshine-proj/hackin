<?php
// Exports the orders of the day, for example export.php?format=csv
// The formats for the shop's staff are csv and json.
require "/home/player/config.php";
require __DIR__ . "/exports.php";

$orders = [
    ["number" => 1, "tea" => "Sencha", "quantity" => 2],
    ["number" => 2, "tea" => "Assam", "quantity" => 1],
];

$class = ucfirst($_GET["format"] ?? "csv") . "Export";
if (!class_exists($class)) {
    http_response_code(404);
    exit("Unknown format\n");
}
$export = new $class($orders);
header("Content-Type: text/plain");
echo $export->render();
