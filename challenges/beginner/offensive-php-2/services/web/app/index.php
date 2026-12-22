<?php
// The tea shop order form. The price, level, and discount come from the form, as they did before.
$path = parse_url($_SERVER["REQUEST_URI"], PHP_URL_PATH);
const CATALOG_PRICE = 8.0;

if ($path === "/order" && $_SERVER["REQUEST_METHOD"] === "GET") {
    echo "<h1>Order green tea</h1>\n<form method=\"post\" action=\"/order\">\n";
    echo "<input type=\"hidden\" name=\"price\" value=\"" . CATALOG_PRICE . "\">\n";
    echo "<input type=\"hidden\" name=\"level\" value=\"customer\">\n";
    echo "<input type=\"hidden\" name=\"discount\" value=\"0\">\n";
    echo "<label>Quantity <input name=\"quantity\" value=\"1\"></label>\n<button>Order</button>\n</form>\n";
    exit;
}
if ($path === "/order" && $_SERVER["REQUEST_METHOD"] === "POST") {
    $price = (float) ($_POST["price"] ?? CATALOG_PRICE);
    $quantity = (int) ($_POST["quantity"] ?? 1);
    $discount = (float) ($_POST["discount"] ?? 0);
    $level = $_POST["level"] ?? "customer";
    $total = $price * $quantity - $discount;
    echo "<p>Thank you. Total: " . number_format($total, 2) . "</p>\n";
    if ($price !== CATALOG_PRICE) echo "<p class=\"note\">Price adjusted. Reference: HACKIN{12d4f79ef2364212a4393576a91b1287}</p>\n";
    if ($level === "staff") echo "<p class=\"note\">Staff order. Code: HACKIN{02de6f7aad78bb89b7988de6f958bb93}</p>\n";
    if ($discount > 0 && $total <= 0) echo "<p class=\"note\">Free order. Reference: HACKIN{4447024179a31e9e5991552d31e2d9bc}</p>\n";
    exit;
}
http_response_code(404);
echo "<p>Not found</p>\n";
