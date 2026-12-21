<?php
// Test one objective by sending orders to the running website.

const ORDER = ["product" => "teapot", "price" => "39", "quantity" => "2", "delivery" => "standard", "message" => "For Lena"];

/** Send the usual order with some changes. A change to null leaves the field out. */
function order(array $changes = []): array
{
    $fields = array_filter(array_merge(ORDER, $changes), fn ($value) => $value !== null);
    $request = curl_init("http://127.0.0.1:8080/order.php");
    curl_setopt_array($request, [
        CURLOPT_RETURNTRANSFER => true,
        CURLOPT_TIMEOUT => 2,
        CURLOPT_POSTFIELDS => http_build_query($fields),
    ]);
    $page = (string) curl_exec($request);
    return [curl_getinfo($request, CURLINFO_RESPONSE_CODE), $page];
}

/** Whether an order is accepted with this total. */
function costs(int $total, array $changes = []): bool
{
    [$status, $page] = order($changes);
    return $status === 200 && str_contains($page, "<p>Total: $total</p>");
}

function refuses(string $field, array $values): bool
{
    foreach ($values as $value) {
        [$status, $page] = order([$field => $value]);
        if ($status !== 400 || str_contains($page, "Total")) return false;
    }
    return true;
}

$objectives = [
    "price" => fn () => costs(83, ["price" => "1"]) && costs(83, ["price" => "-39"])
        && costs(83, ["price" => null]) && costs(83, ["price" => "nonsense"])
        && costs(21, ["product" => "cup", "price" => "0"])
        && costs(29, ["product" => "green-tea"])
        && refuses("product", ["sofa", "", null, ["teapot"], "0"]),
    "quantity" => fn () => costs(44, ["quantity" => "1"]) && costs(395, ["quantity" => "10"])
        && refuses("quantity", ["0", "-1", "11", "1.5", "1e1", "two", "2 pots", "", null, ["2"]]),
    "delivery" => fn () => costs(90, ["delivery" => "express"])
        && refuses("delivery", ["free", "Standard", "", null, ["express"], "0"]),
    "message" => function () {
        $long = str_repeat("é", 100);  // 100 characters, but 200 bytes.
        [$status, $page] = order(["message" => $long]);
        return $status === 200 && str_contains($page, $long)
            && costs(83, ["message" => ""]) && costs(83, ["message" => null])
            && refuses("message", [$long . "x", str_repeat("x", 5000), ["For Lena"]]);
    },
];
if (!isset($objectives[$argv[1] ?? ""])) exit(2);
// Whatever the objective, ordinary orders have to be accepted.
exit(costs(83) && str_contains(order()[1], "Card: For Lena") && $objectives[$argv[1]]() ? 0 : 1);
