# Maintainer notes

## Solution

``` bash
curl -s -d 'price=1&quantity=2&discount=0&level=customer' http://127.0.0.1:8080/order
curl -s -d 'price=8&quantity=1&level=staff&discount=0' http://127.0.0.1:8080/order
curl -s -d 'price=8&quantity=1&level=customer&discount=8' http://127.0.0.1:8080/order
```

-   `hidden-price`: `HACKIN{12d4f79ef2364212a4393576a91b1287}`, shown when the price is not the catalog price.
-   `staff-level`: `HACKIN{02de6f7aad78bb89b7988de6f958bb93}`, shown for the level `staff`.
-   `free-order`: `HACKIN{4447024179a31e9e5991552d31e2d9bc}`, shown when the discount covers the total.

## Security note

The references are made up. The order handler reads the hidden fields as they
are sent. PHP's built-in server listens on 127.0.0.1 inside the container, with
a read-only root filesystem, no capabilities, and no network route. The defensive
partner `beginner-php-form-validation-001` covers the repair.
