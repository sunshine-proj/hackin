<?php
require "db.php";

$text = $_GET["text"] ?? "";

$sql = "SELECT title FROM books WHERE title LIKE '%$text%' ORDER BY title";
$statement = $db->query($sql);

echo "<h1>Search</h1>\n<ul>\n";
foreach ($statement as $book) {
    echo "<li>" . htmlspecialchars($book["title"]) . "</li>\n";
}
echo "</ul>\n";
