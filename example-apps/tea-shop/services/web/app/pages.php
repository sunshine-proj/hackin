<?php
function show_products(PDO $db): void
{
    $text = sent($_GET, "search");
    $statement = $db->prepare("SELECT * FROM products WHERE instr(lower(name), lower(?)) ORDER BY name");
    $statement->execute([$text]);
    echo "<h1>The tea shop</h1>\n<form><input name=\"search\" value=\"" . e($text) . "\"><button>Search</button></form>\n<ul>\n";
    foreach ($statement as $product) echo "<li>" . e($product["name"]) . ": " . $product["price"] . "</li>\n";
    echo "</ul>\n";
}

function show_login(PDO $db): void
{
    echo '<h1>Sign in</h1><form method="post">' . token_field()
        . '<input name="name"><input name="password" type="password"><button>Sign in</button></form>' . "\n";
}

function sign_in(PDO $db): void
{
    $statement = $db->prepare("SELECT * FROM customers WHERE name = ?");
    $statement->execute([sent($_POST, "name")]);
    $customer = $statement->fetch();
    if (!$customer || !password_verify(sent($_POST, "password"), $customer["password"])) {
        stop(401, "Wrong name or password");
    }
    session_regenerate_id(true);
    unset($_SESSION["token"]);
    $_SESSION["customer"] = $customer["id"];
    echo "<p>Welcome, " . e($customer["name"]) . "</p>\n";
}

function sign_out(PDO $db): void
{
    $_SESSION = [];
    session_destroy();
    echo "<p>Signed out</p>\n";
}

function show_orders(PDO $db): void
{
    $statement = $db->prepare("SELECT o.*, p.name FROM orders o JOIN products p ON p.id = o.product_id WHERE customer_id = ?");
    $statement->execute([customer()]);
    echo "<h1>Your orders</h1>\n<ul>\n";
    foreach ($statement as $order) {
        echo "<li>" . $order["quantity"] . " x " . e($order["name"]) . ": " . $order["total"] . "</li>\n";
    }
    echo '</ul><form method="post">' . token_field()
        . '<input name="product"><input name="quantity"><button>Order</button></form>' . "\n";
}

function add_order(PDO $db): void
{
    $customer = customer();
    $limits = ["options" => ["min_range" => 1, "max_range" => 100]];
    $quantity = filter_var(sent($_POST, "quantity"), FILTER_VALIDATE_INT, $limits);
    $statement = $db->prepare("SELECT * FROM products WHERE id = ?");
    $statement->execute([sent($_POST, "product")]);
    $product = $statement->fetch();
    if (!$product || $quantity === false) stop(400, "This order is not possible");
    // The price comes from the database, and never from the form.
    $total = $product["price"] * $quantity;
    $db->prepare("INSERT INTO orders (customer_id, product_id, quantity, total) VALUES (?, ?, ?, ?)")
        ->execute([$customer, $product["id"], $quantity, $total]);
    echo "<p>Thank you. Total: $total</p>\n";
}

/** Each customer has one picture, whose file is named after their number. */
function save_picture(PDO $db): void
{
    $file = "/srv/data/pictures/" . customer() . ".png";
    $picture = $_FILES["picture"] ?? null;
    if (!$picture || $picture["error"] !== UPLOAD_ERR_OK || $picture["size"] > 200_000) stop(400, "Send a small picture");
    $type = (new finfo(FILEINFO_MIME_TYPE))->file($picture["tmp_name"]);
    if ($type !== "image/png") stop(400, "Only PNG pictures are accepted");
    move_uploaded_file($picture["tmp_name"], $file);
    echo "<p>Saved</p>\n";
}

function show_picture(PDO $db): void
{
    $file = "/srv/data/pictures/" . customer() . ".png";
    if (!is_file($file)) stop(404, "No picture yet");
    header("Content-Type: image/png");
    header("X-Content-Type-Options: nosniff");
    readfile($file);
}
