<?php
$db = new PDO("sqlite:/home/player/shop.sqlite");
$db->exec("CREATE TABLE books (id INTEGER PRIMARY KEY, title TEXT, author TEXT, price REAL)");
$db->exec("CREATE TABLE customers (name TEXT, password TEXT)");
$insert = $db->prepare("INSERT INTO books VALUES (?, ?, ?, ?)");
foreach ([
    [1, "Tea for Beginners", "C. Example", 12.5],
    [2, "A Short History of Cups", "A. Sample", 30.0],
    [3, "O'Brien's Kitchen", "B. O'Brien", 18.0],
] as $book) {
    $insert->execute($book);
}
$insert = $db->prepare("INSERT INTO customers VALUES (?, ?)");
$insert->execute(["lena", "blue-teacup"]);
$insert->execute(["omar", "green-saucer"]);
