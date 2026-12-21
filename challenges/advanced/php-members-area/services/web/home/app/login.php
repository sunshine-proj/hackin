<?php
require "common.php";
session_start();

$name = $_POST["name"] ?? "";
$password = $_POST["password"] ?? "";
if (!is_string($name) || !is_string($password)) stop(400, "Name and password are needed");

$statement = $db->prepare("SELECT * FROM members WHERE name = ?");
$statement->execute([$name]);
$member = $statement->fetch();
if (!$member || $member["password"] !== md5($password)) stop(401, "Wrong name or password");

$_SESSION["name"] = $member["name"];
echo "<p>Signed in as " . htmlspecialchars($member["name"]) . "</p>\n";
