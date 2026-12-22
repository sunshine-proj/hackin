<?php
// The reports of the shop. The report kind is named by the visitor, and the class with that name is made.
abstract class Report { abstract public function render(): string; }
class TextReport extends Report { public function render(): string { return "Text report: 12 orders.\n"; } }
class CsvReport extends Report { public function render(): string { return "orders,12\n"; } }
class StaffReport extends Report { public function render(): string { return "Staff report. Tag: HACKIN{1529ad5cbc69cbdeb2d55034616b4f9d}\n"; } }
class BackupReport extends Report { public function render(): string { return "Backup report. Tag: HACKIN{29eff1f6ace9b9139fc59730892e5f09}\n"; } }
class AuditReport extends Report { public function render(): string { return "Audit report. Tag: HACKIN{f7e7a78b8e85cb28081844a41a7cefad}\n"; } }

$path = parse_url($_SERVER["REQUEST_URI"], PHP_URL_PATH);
if ($path === "/reports") {
    // The kinds that the shop has, by name.
    foreach (get_declared_classes() as $name) {
        if (str_ends_with($name, "Report") && $name !== "Report") echo "$name\n";
    }
    exit;
}
if ($path === "/report") {
    $class = $_GET["class"] ?? "TextReport";
    if (!class_exists($class) || !is_subclass_of($class, Report::class) && $class !== Report::class) {
        http_response_code(404);
        exit("No such report\n");
    }
    $report = new $class();
    echo $report->render();
    exit;
}
echo "<h1>The tea shop</h1>\n<p>Reports are at /report?class=NAME. The names are at /reports.</p>\n";
