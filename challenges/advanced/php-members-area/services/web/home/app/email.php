<?php
require "common.php";
session_start();
$member = signed_in_member($db);

if ($_SERVER["REQUEST_METHOD"] === "POST") {
    $email = filter_var($_POST["email"] ?? "", FILTER_VALIDATE_EMAIL);
    if ($email === false) stop(400, "This is not an address");
    $statement = $db->prepare("UPDATE members SET email = ? WHERE name = ?");
    $statement->execute([$email, $member["name"]]);
    $member["email"] = $email;
}
?>
<h1>Your address</h1>
<p>Current address: <?= htmlspecialchars($member["email"]) ?></p>
<form method="post">
<input name="email" type="email">
<button>Save</button>
</form>
