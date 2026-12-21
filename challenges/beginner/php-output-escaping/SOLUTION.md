# Maintainer notes

## Solution

-   `search`, in `search.php`: `<?= htmlspecialchars($text) ?>` in both places.
-   `comments`, in `comments.php`: `<?= htmlspecialchars($comment["name"]) ?>`, and the
    same for `text`. The stored file stays as it is.
-   `links`, in `profile.php`: `<?= htmlspecialchars($website) ?>`, and as the condition:

    ``` php
    <?php if (preg_match("#^https?://#i", $website)): ?>
    ```

The checks read the pages with a real HTML parser, so other correct ways of
escaping count as well. The player's own comments are kept.

## Security note

Players use a shell as uid 1000 through the platform's terminal. The container
has no network route, no capabilities, and a read-only root filesystem.
PHP's
built-in server listens only inside the container. There is no browser in the
lab, so no script ever runs. No port is exposed. The
checks are part of the image, so players cannot change them.

## Limits

128 MiB of memory, half a CPU, and 64 processes.
