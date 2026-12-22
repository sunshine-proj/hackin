<?php
// Finds the lines of the notes that contain a text, for example notes.php?text=tea
$text = $_GET["text"] ?? "";

header("Content-Type: text/plain");
echo shell_exec("grep -i '$text' /home/player/notes.txt");
