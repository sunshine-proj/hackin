<?php
require "db.php";

$id = $_GET["id"] ?? "";

$sql = "SELECT title, author, price FROM books WHERE id = $id";
$statement = $db->query($sql);

$book = $statement->fetch();
echo "<h1>" . htmlspecialchars($book["title"]) . "</h1>\n";
echo "<p>" . htmlspecialchars($book["author"]) . ", " . $book["price"] . "</p>\n";
