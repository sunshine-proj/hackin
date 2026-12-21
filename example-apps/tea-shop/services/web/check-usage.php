<?php
$jar = tempnam("/tmp", "jar");
function send(string $path, ?array $fields = null): array
{
    global $jar;
    $request = curl_init("http://127.0.0.1:8080$path");
    curl_setopt_array($request, [CURLOPT_RETURNTRANSFER => true, CURLOPT_COOKIEFILE => $jar, CURLOPT_COOKIEJAR => $jar, CURLOPT_TIMEOUT => 5]);
    if ($fields !== null) curl_setopt($request, CURLOPT_POSTFIELDS, $fields);
    $body = curl_exec($request);
    $status = curl_getinfo($request, CURLINFO_RESPONSE_CODE);
    unset($request);  // Writes the cookies.
    return [$status, (string) $body];
}
function token(string $page): string
{
    preg_match('/name="token" value="(\w+)"/', send($page)[1], $match);
    return $match[1] ?? "";
}
function check(bool $condition, string $what): void
{
    if ($condition) return;
    fwrite(STDERR, "Failed: $what\n");
    exit(1);
}
$png = base64_decode("iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNk+M9QDwADhgGAWjR9awAAAABJRU5ErkJggg==");

check(str_contains(send("/")[1], "Teapot"), "catalog");
check(substr_count(send("/?search=" . urlencode("grandma's"))[1], "<li>") === 1, "search");
check(send("/orders")[0] === 401, "orders need a sign-in");
check(send("/login", ["token" => token("/login"), "name" => "lena", "password" => "wrong"])[0] === 401, "wrong password");
check(str_contains(send("/login", ["token" => token("/login"), "name" => "lena", "password" => "blue-teacup"])[1], "Welcome, lena"), "sign-in");
check(str_contains(send("/orders", ["token" => token("/orders"), "product" => 2, "quantity" => 2])[1], "Total: 78"), "order");
check(str_contains(send("/orders")[1], "2 x Teapot: 78"), "list of orders");
check(send("/orders", ["token" => token("/orders"), "product" => 2, "quantity" => -1])[0] === 400, "negative quantity");
check(send("/orders", ["product" => 2, "quantity" => 1])[0] === 403, "missing token");
check(send("/picture", ["token" => token("/orders"), "picture" => new CURLStringFile($png, "me.png", "image/png")])[0] === 200, "upload");
check(send("/picture")[1] === $png, "picture");
check(send("/picture", ["token" => token("/orders"), "picture" => new CURLStringFile("text", "me.png", "image/png")])[0] === 400, "wrong type");
check(send("/logout", ["token" => token("/orders")])[0] === 200 && send("/orders")[0] === 401, "sign-out");
unlink($jar);
