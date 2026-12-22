<?php
// The tea shop. Each page is a file in pages/, and the page parameter names it.
$page = $_GET["page"] ?? "home";
echo "<!doctype html>\n<h1>The tea shop</h1>\n<nav><a href=\"?page=home\">Home</a> <a href=\"?page=about\">About</a></nav>\n";
include __DIR__ . "/pages/" . $page;
