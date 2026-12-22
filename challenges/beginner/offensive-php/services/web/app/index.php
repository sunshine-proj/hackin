<?php
// The tea shop: search and comments. Visitor text is written to the page as it was sent.
$path = parse_url($_SERVER["REQUEST_URI"], PHP_URL_PATH);
$comments_file = "/srv/data/comments.txt";

if ($path === "/comments") {
    if ($_SERVER["REQUEST_METHOD"] === "POST") {
        $text = str_replace(["\r", "\n"], " ", $_POST["comment"] ?? "");
        file_put_contents($comments_file, $text . "\n", FILE_APPEND);
        echo "<p>Thank you for your comment.</p>\n";
        exit;
    }
    $comments = is_file($comments_file) ? file($comments_file, FILE_IGNORE_NEW_LINES) : [];
    echo "<h1>Comments</h1>\n<ul>\n";
    $pictures = false;
    foreach ($comments as $comment) {
        echo "<li>$comment</li>\n";
        if (stripos($comment, "<img") !== false) $pictures = true;
    }
    echo "</ul>\n";
    // The moderation tool was meant to show its note for pictures. It also shows it for markup. Left in by mistake.
    if ($pictures) echo "<p class=\"moderator\">Moderator note: HACKIN{42fd1736b0fb991760ab657b48c9a2ef}</p>\n";
    exit;
}

$search = $_GET["search"] ?? "";
$products = ["Green tea", "Black tea", "Mint infusion", "Rooibos"];
echo "<h1>The tea shop</h1>\n";
echo "<form><input name=\"search\" value=\"$search\"><button>Search</button></form>\n";
echo "<p>Results for $search</p>\n<ul>\n";
foreach ($products as $product) {
    if ($search === "" || stripos($product, $search) !== false) echo "<li>$product</li>\n";
}
echo "</ul>\n";
if (strpos($search, "<") !== false) echo "<p class=\"moderator\">Moderator note: HACKIN{457489f2b1c9a1bf0e6bf8c8d3ab0c17}</p>\n";
if (strpos($search, "\"") !== false) echo "<p class=\"moderator\">Moderator note: HACKIN{d98de923810bde6d2b82c24bde08bb9e}</p>\n";
