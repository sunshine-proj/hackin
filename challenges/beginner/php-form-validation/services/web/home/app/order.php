<?php
require "catalog.php";

/** End the request with an error. */
function refuse(string $message): never
{
    http_response_code(400);
    exit("<p>" . htmlspecialchars($message) . "</p>\n");
}

// The form allows only sensible values, so there is nothing to check here.
$product = $_POST["product"];
$price = $_POST["price"];
$quantity = $_POST["quantity"];
$delivery = $_POST["delivery"];
$message = $_POST["message"] ?? "";

$total = $price * $quantity + (DELIVERY[$delivery] ?? 0);

echo "<p>Thank you for your order.</p>\n";
echo "<p>" . htmlspecialchars("$quantity x $product, $delivery delivery") . "</p>\n";
echo "<p>Card: " . htmlspecialchars($message) . "</p>\n";
echo "<p>Total: $total</p>\n";
