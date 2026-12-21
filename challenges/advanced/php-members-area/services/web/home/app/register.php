<?php
require "common.php";

$name = $_POST["name"] ?? "";
$password = $_POST["password"] ?? "";
if (!is_string($name) || !preg_match('/^[a-z0-9]{3,30}$/', $name)) stop(400, "Choose another name");
if (!is_string($password) || strlen($password) < 8) stop(400, "Choose a longer password");

$statement = $db->prepare("INSERT OR IGNORE INTO members VALUES (?, ?, ?)");
$statement->execute([$name, md5($password), "$name@club.example"]);
if ($statement->rowCount() === 0) stop(409, "This name is taken");
echo "<p>Welcome to the club, $name</p>\n";
