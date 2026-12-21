<?php
require "common.php";
session_start();

// Let the browser forget the session.
setcookie(session_name(), "", 1, "/");
echo "<p>Signed out</p>\n";
