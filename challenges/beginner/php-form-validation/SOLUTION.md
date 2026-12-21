# Maintainer notes

## Solution

In `~/app/order.php`, replace the lines from `$product` to `$total`:

``` php
$product = $_POST["product"] ?? null;
if (!is_string($product) || !isset(PRODUCTS[$product])) refuse("Unknown product");

$range = ["options" => ["min_range" => 1, "max_range" => 10]];
$quantity = filter_var($_POST["quantity"] ?? null, FILTER_VALIDATE_INT, $range);
if ($quantity === false) refuse("The quantity must be between 1 and 10");

$delivery = $_POST["delivery"] ?? null;
if (!is_string($delivery) || !isset(DELIVERY[$delivery])) refuse("Unknown way of delivery");

$message = $_POST["message"] ?? "";
if (!is_string($message) || mb_strlen($message) > 100) refuse("The message is too long");

$total = PRODUCTS[$product] * $quantity + DELIVERY[$delivery];
```

-   `price`: the first part and the calculation. `price` is not read any more.
-   `quantity`, `delivery`, and `message`: one part each.

## Security note

Players use a shell as uid 1000 through the platform's terminal. The container
has no network route, no capabilities, and a read-only root filesystem.
PHP's
built-in server listens only inside the container, and orders are not stored. No port is exposed. The
checks are part of the image, so players cannot change them.

## Limits

128 MiB of memory, half a CPU, and 64 processes.
