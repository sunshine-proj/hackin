<?php
$db = new PDO("sqlite:/srv/data/shop.sqlite");
$db->exec("CREATE TABLE products (id INTEGER PRIMARY KEY, name TEXT, price REAL)");
$db->exec("CREATE TABLE customers (id INTEGER PRIMARY KEY, name TEXT UNIQUE, password TEXT)");
$db->exec("CREATE TABLE orders (id INTEGER PRIMARY KEY, customer_id INT, product_id INT, quantity INT, total REAL)");
$product = $db->prepare("INSERT INTO products (name, price) VALUES (?, ?)");
foreach ([["Green tea", 12.5], ["Teapot", 39], ["Grandma's cup", 8]] as $row) $product->execute($row);
$customer = $db->prepare("INSERT INTO customers (name, password) VALUES (?, ?)");
foreach ([["lena", "blue-teacup"], ["omar", "green-saucer"]] as [$name, $password]) {
    $customer->execute([$name, password_hash($password, PASSWORD_DEFAULT)]);
}
