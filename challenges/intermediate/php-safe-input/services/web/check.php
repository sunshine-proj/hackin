<?php
// Test one objective on the running website.

const HOME = "/home/player";

/** Return the status, the content, and the address of a redirect. */
function get(string $page, array $query = []): array
{
    $request = curl_init("http://127.0.0.1:8080/$page.php?" . http_build_query($query));
    $location = null;
    curl_setopt_array($request, [
        CURLOPT_RETURNTRANSFER => true,
        CURLOPT_TIMEOUT => 2,
        CURLOPT_HEADERFUNCTION => function ($request, $line) use (&$location) {
            if (preg_match('/^Location: ?(.*?)\r?\n$/i', $line, $match)) $location = $match[1];
            return strlen($line);
        },
    ]);
    $content = (string) curl_exec($request);
    return [curl_getinfo($request, CURLINFO_RESPONSE_CODE), $content, $location];
}

function need(bool $condition): void
{
    if (!$condition) exit(1);
}

$objectives = [
    "pages" => function () {
        need(str_contains(get("page")[1], "Welcome to the tea club"));
        need(str_contains(get("page", ["name" => "contact"])[1], "Open since 1987"));
        $probe = "/tmp/check" . bin2hex(random_bytes(4));
        register_shutdown_function(fn () => @unlink("$probe.php"));
        file_put_contents("$probe.php", '<?php echo "ran:" . 6 * 7;');
        $names = ["../app/leave", "../../../..$probe", $probe, "../pages/contact", "missing", "", "contact\0", "Contact/"];
        foreach ($names as $name) {
            [$status, $content] = get("page", ["name" => $name]);
            need($status === 404 && !str_contains($content, "ran:42") && !str_contains($content, "1987"));
        }
        need(get("page", ["name" => ["contact"]])[0] === 404);
    },
    "documents" => function () {
        need(get("document", ["file" => "program.txt"])[1] === "Program for spring\n");
        need(get("document", ["file" => "2025/annual report.txt"])[1] === "Report for 2025\n");
        $files = [
            "../notes.txt", "....//notes.txt", "2025/....//....//notes.txt", HOME . "/notes.txt",
            // The path of this directory begins like that of the documents.
            "../documents-internal/contract.txt", "....//documents-internal/contract.txt",
            "2025", "", "missing.txt",
        ];
        foreach ($files as $file) {
            [$status, $content] = get("document", ["file" => $file]);
            need($status === 404 && !preg_match("/contract|degrees|Report/", $content));
        }
    },
    "notes" => function () {
        $lines = file(HOME . "/notes.txt");
        // Every text is only a text, also if it means something to the shell or to grep.
        $expected = [
            "TEA" => [0, 1], "--force" => [1], "Grandma's" => [2], "50%" => [2], "a.c" => [3],
            "\$HOME" => [4], "coffee" => [], "-e" => [], "tea' ; echo 'ran:42" => [], "\$(echo tea)" => [],
            "`echo tea`" => [], "' /etc/passwd '" => [], "--file=/etc/hostname" => [], "tea|mint" => [],
        ];
        foreach ($expected as $text => $numbers) {
            [$status, $content] = get("notes", ["text" => $text]);
            need($status === 200);
            need(trim($content) === trim(implode("", array_map(fn ($i) => $lines[$i], $numbers))));
        }
    },
    "redirects" => function () {
        need(get("leave")[2] === "/page.php");
        foreach (["/page.php?name=contact", "/notes.php?text=https://tea.example/"] as $to) {
            [$status, , $location] = get("leave", ["to" => $to]);
            need($status === 303 && $location === $to);
        }
        $addresses = [
            "https://evil.example/", "//evil.example/", "/\\evil.example/", "\\\\evil.example/", "/\t/evil.example/",
            "javascript:alert(1)", "evil.example", "", "https:evil.example",
        ];
        foreach ($addresses as $to) {
            [$status, , $location] = get("leave", ["to" => $to]);
            // Refused, or led to the start page.
            need(($status === 303 && $location === "/page.php") || $status === 400);
        }
    },
];
if (!isset($objectives[$argv[1] ?? ""])) exit(2);
// Whatever the objective, the club has to keep working.
need(str_contains(get("page")[1], "tea club") && get("document", ["file" => "program.txt"])[0] === 200);
need(str_contains(get("notes", ["text" => "green"])[1], "80 degrees") && get("leave")[0] === 303);
$objectives[$argv[1]]();
