<?php
$text = $_GET["text"] ?? "";
$teas = ["Green tea", "Black tea", "Grandma's blend", "Milk & honey"];
?>
<!doctype html>
<title>Search</title>
<form><input name="text" value="<?= $text ?>"><button>Search</button></form>
<p id="question">You searched for: <?= $text ?></p>
<ul>
<?php foreach ($teas as $tea): ?>
<?php if ($text !== "" && stripos($tea, $text) !== false): ?>
<li><?= htmlspecialchars($tea) ?></li>
<?php endif ?>
<?php endforeach ?>
</ul>
