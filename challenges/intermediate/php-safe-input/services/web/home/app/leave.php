<?php
// Leads visitors on after they signed out, for example leave.php?to=/page.php
$to = $_GET["to"] ?? "/page.php";

header("Location: $to", true, 303);
