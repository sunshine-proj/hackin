<?php
// Previews the price list in a color and size, for example preview.php?color=red&size=18
// The colors are green, red, and black, and the sizes 10 to 24.
require "/home/player/config.php";

$isMember = ($_COOKIE["card"] ?? "") === MEMBER_CARD;
$color = "green";
$size = 14;
$footer = "footer.html";

// Takes the visitor's choices.
extract($_GET);

$price = $isMember ? "Sencha 11.25 (member price)" : "Sencha 12.50";
echo "<p style=\"color: $color; font-size: {$size}px\">$price</p>\n";
readfile(__DIR__ . "/parts/" . $footer);
