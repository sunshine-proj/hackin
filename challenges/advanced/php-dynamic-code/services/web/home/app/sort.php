<?php
// Lists the teas, for example sort.php?by=price
// Visitors may sort by name or by price.
$teas = [
    ["name" => "Sencha", "price" => 12.5, "cost" => 4.1],
    ["name" => "Assam", "price" => 8.9, "cost" => 2.3],
    ["name" => "Rooibos", "price" => 6.4, "cost" => 1.7],
];
$by = $_GET["by"] ?? "name";

$compare = eval("return fn (\$a, \$b) => \$a['$by'] <=> \$b['$by'];");
usort($teas, $compare);

header("Content-Type: text/plain");
foreach ($teas as $tea) {
    printf("%-10s %6.2f\n", $tea["name"], $tea["price"]);
}
