<?php
/** Make a text safe to show in a page. */
function e(string $text): string
{
    return htmlspecialchars($text, ENT_QUOTES);
}

/** End the request with an error. */
function stop(int $status, string $message): never
{
    http_response_code($status);
    exit("<p>" . e($message) . "</p>\n");
}

/** Return a text that was sent, or an empty one. */
function sent(array $source, string $name): string
{
    return is_string($source[$name] ?? null) ? $source[$name] : "";
}

/** Return the number of the customer who has signed in, or end the request. */
function customer(): int
{
    return $_SESSION["customer"] ?? stop(401, "Sign in first");
}

/** The hidden field that shows that a form came from this website. */
function token_field(): string
{
    $_SESSION["token"] ??= bin2hex(random_bytes(16));
    return '<input type="hidden" name="token" value="' . $_SESSION["token"] . '">';
}

function check_token(): void
{
    $token = $_SESSION["token"] ?? "";
    if ($token === "" || !hash_equals($token, sent($_POST, "token"))) stop(403, "Open the form again");
}
