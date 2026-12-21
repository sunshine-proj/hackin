<h1>Annual report</h1>
<?php
// The file was never copied to this server.
$text = file_get_contents("/srv/app/data/report.txt");
echo $text === false ? "<p>The report is not available.</p>" : htmlspecialchars($text);
