<?php
require "shop.inc.php";
page_start("Sign in");
?>
<form method="post">
  <label>Name <input name="name"></label>
  <label>Password <input name="password" type="password"></label>
  <button>Sign in</button>
</form>
<?php
if ($_SERVER["REQUEST_METHOD"] === "POST") {
    $name = $_POST["name"] ?? "";
    $password = $_POST["password"] ?? "";
    $rows = run_query("SELECT name, profile FROM users WHERE name = '$name' AND password = '$password'");
    if ($rows) {
        [$user, $profile] = $rows[0];
        echo "<p>Signed in as " . htmlspecialchars($user) . "</p>";
        echo "<p>Profile: " . htmlspecialchars($profile) . "</p>";
    } else {
        echo "<p>Wrong name or password.</p>";
    }
}
echo "</body></html>";
