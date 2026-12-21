<?php
// This code is vulnerable on purpose. Never build queries like this.

/** Run a query and return its rows. Shows the query, and any error, to the visitor. */
function run_query(string $sql): array
{
    echo "<p>Query:</p><pre>" . htmlspecialchars($sql) . "</pre>";
    try {
        $db = new mysqli("db", "web", getenv("DB_PASSWORD"), "shop");
        return $db->query($sql)->fetch_all(MYSQLI_NUM);
    } catch (mysqli_sql_exception $error) {
        echo "<p>Database error: " . htmlspecialchars($error->getMessage()) . "</p>";
        return [];
    }
}

function page_start(string $title): void
{
    echo "<!doctype html><html lang='en'><head><meta charset='UTF-8'><title>$title</title></head>";
    echo "<body><p><a href='/'>Products</a> | <a href='/login.php'>Sign in</a></p><h1>$title</h1>";
}
