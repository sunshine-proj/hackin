<?php
// Shows a member's website, for example profile.php?website=https://tea.example/
$website = $_GET["website"] ?? "";
?>
<!doctype html>
<title>Profile</title>
<h1>Lena</h1>
<?php if ($website !== ""): ?>
<p><a href="<?= $website ?>">My website</a></p>
<?php endif ?>
