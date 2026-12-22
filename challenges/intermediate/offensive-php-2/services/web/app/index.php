<?php
// The tea shop's members area. The session keeps the id that the visitor sent, also after the sign-in.
session_start();
$path = parse_url($_SERVER["REQUEST_URI"], PHP_URL_PATH);
$method = $_SERVER["REQUEST_METHOD"];
if ($path === "/login" && $method === "POST") {
    if (($_POST["name"] ?? "") === "admin" && ($_POST["password"] ?? "") === "parcel-admin-2026") {
        // The id is not renewed here, so the session keeps the id that was sent before the sign-in.
        $_SESSION["user"] = "admin";
        echo "Welcome back.\n";
    } else {
        http_response_code(401);
        echo "Wrong name or password\n";
    }
    exit;
}
if ($path === "/share" && $method === "POST") {
    file_put_contents("/srv/data/inbox", $_POST["sid"] ?? "");
    echo "Thank you. The office will look at the link.\n";
    exit;
}
if (str_starts_with($path, "/members")) {
    if (($_SESSION["user"] ?? "") !== "admin") {
        http_response_code(401);
        echo "Sign in first\n";
        exit;
    }
    if ($path === "/members") echo "Members. Tag: HACKIN{62ce797dfc41fbf9bb9df13b2ed61183}\n";
    if ($path === "/members/profile") echo "Profile of the administrator. Note: HACKIN{3ac1792e5cd237d001fa45f35ac9046b}\n";
    if ($path === "/members/keys") echo "Keys of the shop. Tag: HACKIN{f03073e647d684922e5b08b2aa8c2115}\n";
    exit;
}
echo "<h1>The tea shop</h1>\n<p>Members sign in at /login.</p>\n";
