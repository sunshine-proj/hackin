<?php
// The staff area. Its session token is md5 of the minute and the word staff, so anyone who knows the clock can make one.
$path = parse_url($_SERVER["REQUEST_URI"], PHP_URL_PATH);
if (str_starts_with($path, "/staff")) {
    $minute = intdiv(time(), 60);
    $sent = $_COOKIE["session"] ?? "";
    // The token of this minute or of the minute before it is accepted.
    if (!in_array($sent, [md5("$minute|staff"), md5(($minute - 1) . "|staff")], true)) {
        http_response_code(401);
        exit("Sign in first\n");
    }
    if ($path === "/staff") echo "Staff home. Tag: HACKIN{0c1f9cd9697edf9485055e0cb93e8eae}\n";
    if ($path === "/staff/payroll") echo "Payroll. Tag: HACKIN{b8bae3e78f7c8b906009f8a639f522ca}\n";
    if ($path === "/staff/keys") echo "Keys. Tag: HACKIN{04483dfa940323103a2e555b58541da1}\n";
    exit;
}
echo "<h1>The tea shop</h1>\n<p>Staff sign in at the office.</p>\n";
