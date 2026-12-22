<?php
// The tea shop's reports and staff page. Errors are shown to visitors while the shop is being set up.
$path = parse_url($_SERVER["REQUEST_URI"], PHP_URL_PATH);
$report_key = "HACKIN{d76a5781fb5816690ad211c2b0664b81}";
$staff_note = "HACKIN{27134f478aebeb03fe10410cce07b418}";

if ($path === "/report") {
    $month = (int) ($_GET["month"] ?? 1);
    if ($month < 1 || $month > 12) {
        throw new RuntimeException("Month $month is outside the report settings. Report key: $report_key");
    }
    echo "<h1>Report for month $month</h1>\n<p>12 orders this year.</p>\n";
    exit;
}
if ($path === "/staff") {
    $key = $_GET["key"] ?? "";
    if ($key !== $report_key) {
        throw new RuntimeException("Unknown key $key. Support reference: HACKIN{a4ca0e5c7cda751bd1c0ea49ee4397ce}. Database: /srv/data/staff.sqlite");
    }
    echo "<h1>Staff page</h1>\n<p>Note for the staff: $staff_note</p>\n";
    exit;
}
echo "<h1>The tea shop</h1>\n<p>Reports and the staff page are for the office.</p>\n";
