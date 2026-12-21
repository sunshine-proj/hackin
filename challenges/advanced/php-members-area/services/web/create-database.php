<?php
$db = new PDO("sqlite:/home/player/members.sqlite");
$db->exec("CREATE TABLE members (name TEXT PRIMARY KEY, password TEXT NOT NULL, email TEXT NOT NULL)");
$insert = $db->prepare("INSERT INTO members VALUES (?, ?, ?)");
$insert->execute(["lena", md5("blue-teacup"), "lena@club.example"]);
$insert->execute(["omar", md5("green-saucer"), "omar@club.example"]);
