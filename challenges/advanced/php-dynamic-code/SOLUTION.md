# Maintainer notes

## Solution

-   `functions`, in `format.php`: a map of the four names to first-class callables,
    such as `"strtoupper" => strtoupper(...)`, and status 400 for anything that is
    not a string key of the map.
-   `classes`, in `export.php`: `["csv" => CsvExport::class, "json" => JsonExport::class]`
    instead of building the class name, and status 404 for other values.
-   `code`, in `sort.php`: `in_array($by, ["name", "price"], true)`, status 400
    otherwise, and `usort($teas, fn ($a, $b) => $a[$by] <=> $b[$by])` without
    `eval`.
-   `variables`, in `preview.php`: no `extract`. Read `color` and `size` from
    `$_GET`, check `color` against the three names and `size` with `ctype_digit`
    and the range, and answer 400 otherwise.

Incomplete repairs that the end-to-end test tries, and the checks refuse:

-   a longer list of forbidden functions, which misses `SYSTEM` and `popen`;
-   a comparison with `"BackupExport"`, which misses `backup` with other capitals;
-   removing single quotes before `eval`, which still allows sorting by `cost`;
-   `extract()` of only `color` and `size`, which takes any value, including
    HTML. (`EXTR_SKIP` fails too, because it ignores the honest choices.)

The flag for a member, `TEA-4711`, and the password in `config.php` are made up.

## Security note

Players use a shell as uid 1000 through the platform's terminal. The container
has no network route, no capabilities, and a read-only root filesystem. The PHP
server listens only inside the container, and runs as the player, so the
weaknesses give nothing that the terminal does not already give.
No port is exposed. The checks are part of the image, so players cannot change
them.

## Limits

128 MiB of memory, half a CPU, and 64 processes.
