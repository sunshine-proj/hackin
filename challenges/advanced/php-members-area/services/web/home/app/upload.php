<?php
require "common.php";
session_start();
$member = signed_in_member($db);

$picture = $_FILES["picture"] ?? null;
if (!$picture || $picture["error"] !== UPLOAD_ERR_OK) stop(400, "Send a picture");
if ($picture["type"] !== "image/png") stop(400, "Only PNG pictures are accepted");

$file = $picture["name"];
move_uploaded_file($picture["tmp_name"], __DIR__ . "/uploads/$file");
echo "Saved as /uploads/$file\n";
