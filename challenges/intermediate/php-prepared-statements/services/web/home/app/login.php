<?php
require "db.php";

$name = $_POST["name"] ?? "";
$password = $_POST["password"] ?? "";

// A real shop must store hashes, and compare them with password_verify().
$sql = "SELECT name FROM customers WHERE name = '$name' AND password = '$password'";
$statement = $db->query($sql);

$customer = $statement->fetch();
if ($customer) {
    echo "<p>Welcome, " . htmlspecialchars($customer["name"]) . "</p>\n";
} else {
    echo "<p>Wrong name or password</p>\n";
}
