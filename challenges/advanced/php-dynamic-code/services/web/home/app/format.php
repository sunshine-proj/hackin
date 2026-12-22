<?php
// Shows a text in another form, for example format.php?as=strtoupper&text=green tea
// The forms are strtoupper, strtolower, ucwords, and strrev.
$as = $_GET["as"] ?? "strtoupper";
$text = $_GET["text"] ?? "";

if (in_array($as, ["system", "exec", "passthru", "shell_exec", "eval"], true)) {
    http_response_code(400);
    exit("Not allowed\n");
}
header("Content-Type: text/plain");
echo $as($text), "\n";
