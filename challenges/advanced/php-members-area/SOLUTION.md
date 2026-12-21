# Maintainer notes

## Solution

-   `password-storage`: in `register.php`, store
    `password_hash($password, PASSWORD_DEFAULT)`. In `login.php`:

    ``` php
    $old = $member && hash_equals($member["password"], md5($password));
    if (!$member || !($old || password_verify($password, $member["password"]))) {
        stop(401, "Wrong name or password");
    }
    if ($old) {
        $db->prepare("UPDATE members SET password = ? WHERE name = ?")
            ->execute([password_hash($password, PASSWORD_DEFAULT), $name]);
    }
    ```

-   `session-numbers`: `session_regenerate_id(true);` in `login.php`, before the
    name is stored, and `session_destroy();` in `logout.php`.
-   `forged-requests`: in `email.php`, after the member is known:

    ``` php
    $token = $_SESSION["token"] ??= bin2hex(random_bytes(16));
    if ($_SERVER["REQUEST_METHOD"] === "POST") {
        $sent = $_POST["token"] ?? "";
        if (!is_string($sent) || !hash_equals($token, $sent)) stop(403, "Open the form again");
    ```

    And in the form: `<input type="hidden" name="token" value="<?= $token ?>">`
-   `uploads`: in `upload.php`:

    ``` php
    $type = (new finfo(FILEINFO_MIME_TYPE))->file($picture["tmp_name"]);
    if ($type !== "image/png") stop(400, "Only PNG pictures are accepted");
    $file = bin2hex(random_bytes(16)) . ".png";
    ```

-   `cookie-content`: in `design.php`, `json_encode` and `json_decode(..., true)`
    instead of `serialize` and `unserialize`, and
    `if ($design !== "dark") $design = "light";`

The checks add members of their own and remove them again, so they can be
repeated.

## Security note

Players use a shell as uid 1000 through the platform's terminal. The container
has no network route, no capabilities, and a read-only root filesystem. PHP's
built-in server listens only inside the container, and the members are made up.
Players can run their own PHP code there, which gives them nothing beyond the
shell that they already have.
No port is exposed. The checks are part of the image, so players cannot change
them.

## Limits

128 MiB of memory, one CPU, and 64 processes. Hashing passwords is slow on
purpose, so half a CPU would bring the check close to its limit of 5 seconds.
