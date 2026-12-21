<?php
// Receives every request, and calls the function that belongs to it in pages.php.
require __DIR__ . "/helpers.php";
require __DIR__ . "/pages.php";

session_start();
$db = new PDO("sqlite:/srv/data/shop.sqlite");
$db->setAttribute(PDO::ATTR_ERRMODE, PDO::ERRMODE_EXCEPTION);
$db->setAttribute(PDO::ATTR_DEFAULT_FETCH_MODE, PDO::FETCH_ASSOC);

$pages = [
    "GET /" => "show_products",
    "GET /login" => "show_login",
    "POST /login" => "sign_in",
    "POST /logout" => "sign_out",
    "GET /orders" => "show_orders",
    "POST /orders" => "add_order",
    "POST /picture" => "save_picture",
    "GET /picture" => "show_picture",
];
$route = $_SERVER["REQUEST_METHOD"] . " " . parse_url($_SERVER["REQUEST_URI"], PHP_URL_PATH);
if (!isset($pages[$route])) stop(404, "Not found");
if ($_SERVER["REQUEST_METHOD"] === "POST") check_token();
$pages[$route]($db);
