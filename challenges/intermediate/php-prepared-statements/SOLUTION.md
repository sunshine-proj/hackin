# Maintainer notes

## Solution

-   `search`, in `search.php`:

    ``` php
    $statement = $db->prepare("SELECT title FROM books WHERE title LIKE ? ORDER BY title");
    $statement->execute(["%" . $text . "%"]);
    ```

-   `login`, in `login.php`:

    ``` php
    $statement = $db->prepare("SELECT name FROM customers WHERE name = ? AND password = ?");
    $statement->execute([$name, $password]);
    ```

-   `book`, in `book.php`: a placeholder for the number, and
    `http_response_code(404)` if `fetch()` returns `false`.
-   `sorting`, in `list.php`:
    `if (!in_array($sort, ["title", "author", "price"], true)) $sort = "title";`

The passwords are stored as plain text to keep the example short. The page
`login.php` says so in a comment.

## Security note

Players use a shell as uid 1000 through the platform's terminal. The container
has no network route, no capabilities, and a read-only root filesystem. PHP's
built-in server listens only inside the container, and the database is a file
with made-up data. No
port is exposed. The checks are part of the image, so players cannot change
them.

## Limits

128 MiB of memory, half a CPU, and 64 processes.
