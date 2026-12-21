<?php
require "db.php";

$sort = $_GET["sort"] ?? "title";

$sql = "SELECT title, price FROM books ORDER BY $sort";
$statement = $db->query($sql);

echo "<h1>All books</h1>\n<ul>\n";
foreach ($statement as $book) {
    echo "<li>" . htmlspecialchars($book["title"]) . ": " . $book["price"] . "</li>\n";
}
echo "</ul>\n";
