<?php
session_start();
$_SESSION["visits"] = ($_SESSION["visits"] ?? 0) + 1;
?>
<h1>Welcome, member</h1>
<p>Visits: <?= $_SESSION["visits"] ?></p>
<p><a href="/report.php">Annual report</a></p>
