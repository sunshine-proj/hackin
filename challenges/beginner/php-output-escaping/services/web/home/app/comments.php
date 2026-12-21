<?php
// Comments are stored as they were written, and shown to every visitor.
$file = "/home/player/comments.json";
$comments = is_file($file) ? json_decode(file_get_contents($file), true) : [];

if ($_SERVER["REQUEST_METHOD"] === "POST") {
    $comments[] = ["name" => $_POST["name"] ?? "", "text" => $_POST["text"] ?? ""];
    file_put_contents($file, json_encode($comments));
}
?>
<!doctype html>
<title>Comments</title>
<form method="post"><input name="name"><textarea name="text"></textarea><button>Send</button></form>
<?php foreach ($comments as $comment): ?>
<article><h2><?= $comment["name"] ?></h2><p><?= $comment["text"] ?></p></article>
<?php endforeach ?>
