<?php
// Shows a page of the club, for example page.php?name=contact
$name = $_GET["name"] ?? "welcome";

include "/home/player/pages/" . $name . ".php";
