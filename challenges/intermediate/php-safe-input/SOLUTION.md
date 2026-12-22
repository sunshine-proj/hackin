# Maintainer notes

## Solution

-   `pages`, in `page.php`, before `include`:

    ``` php
    if (!in_array($name, ["welcome", "contact"], true)) {
        http_response_code(404);
        exit("Not found\n");
    }
    ```

-   `documents`, in `document.php`, instead of the lines from the comment to `if`:

    ``` php
    $directory = "/home/player/documents/";
    $path = realpath($directory . $file);
    if ($path === false || !str_starts_with($path, $directory) || !is_file($path)) {
    ```

    Without the slash at the end, `documents-internal` would be accepted.
-   `notes`, in `notes.php`, instead of the last line:

    ``` php
    foreach (file("/home/player/notes.txt") as $line) {
        if ($text === "" || stripos($line, $text) !== false) echo $line;
    }
    ```

    `escapeshellarg` alone is not enough: grep would still read a text that begins
    with a hyphen as an option, and a dot as any character.
-   `redirects`, in `leave.php`, before `header`:

    ``` php
    if (!preg_match('~^/[^/\\\\\s][^\\\\\s]*$~', $to)) $to = "/page.php";
    ```

## Security note

Players use a shell as uid 1000 through the platform's terminal. The container
has no network route, no capabilities, and a read-only root filesystem.
PHP's
built-in server listens only inside the container, and all texts are made up.
Players can run commands through one of the pages, which gives them nothing
beyond the shell that they already have. No port is exposed. The
checks are part of the image, so players cannot change them.

## Limits

128 MiB of memory, half a CPU, and 64 processes.
