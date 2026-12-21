<?php
require "common.php";

// Counts the members and saves the result. This page needs no change.
$report = new Report();
$report->file = "/tmp/report.txt";
$report->text = $db->query("SELECT count(*) FROM members")->fetchColumn() . " members\n";
unset($report);
echo file_get_contents("/tmp/report.txt");
