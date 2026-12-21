<?php
require "shop.inc.php";
page_start("Products");
$search = $_GET["search"] ?? "";
?>
<form>
  <label>Search <input name="search" value="<?= htmlspecialchars($search) ?>"></label>
  <button>Search</button>
</form>
<?php
$rows = run_query("SELECT name, price FROM products WHERE released = 1 AND name LIKE '%$search%'");
echo "<ul>";
foreach ($rows as [$name, $price]) {
    echo "<li>" . htmlspecialchars("$name: $price") . "</li>";
}
echo "</ul></body></html>";
