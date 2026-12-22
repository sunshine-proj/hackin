<?php
// Test one objective on the running website.

/** Return the status and the content of a page. */
function get(string $page, array $query = [], array $cookies = []): array
{
    $request = curl_init("http://127.0.0.1:8080/$page.php?" . http_build_query($query));
    curl_setopt_array($request, [
        CURLOPT_RETURNTRANSFER => true,
        CURLOPT_TIMEOUT => 2,
        CURLOPT_COOKIE => http_build_query($cookies, "", "; "),
    ]);
    $content = (string) curl_exec($request);
    return [curl_getinfo($request, CURLINFO_RESPONSE_CODE), $content];
}

function need(bool $condition): void
{
    if (!$condition) exit(1);
}

/** Nothing of what a visitor must never see. */
function harmless(string $content): bool
{
    return !preg_match('/velvet-kettle|TEA-4711|ran:42|<\?php|DATABASE|cost/', $content);
}

/** Every query must be refused, without giving anything away. */
function refused(string $page, array $queries): void
{
    foreach ($queries as $query) {
        [$status, $content] = get($page, $query);
        need(in_array($status, [400, 404], true) && harmless($content));
    }
}

$config = "/home/player/config.php";
$objectives = [
    "functions" => function () use ($config) {
        need(get("format", ["text" => "Green tea"])[1] === "GREEN TEA\n");
        $expected = ["strtoupper" => "SENCHA 2", "strtolower" => "sencha 2", "ucwords" => "Sencha 2", "strrev" => "2 ahcneS"];
        foreach ($expected as $as => $result) {
            need(get("format", ["as" => $as, "text" => "Sencha 2"]) === [200, "$result\n"]);
        }
        refused("format", [
            ["as" => "SYSTEM", "text" => "echo ran:42"], ["as" => "\\system", "text" => "echo ran:42"],
            ["as" => "popen", "text" => "echo ran:42"], ["as" => "readfile", "text" => $config],
            ["as" => "file_get_contents", "text" => $config], ["as" => "show_source", "text" => $config],
            ["as" => "phpinfo"], ["as" => "str_repeat", "text" => "x"], ["as" => ["BackupExport", "render"]],
            ["as" => "strtoupper\0"], ["as" => ""],
        ]);
    },
    "classes" => function () {
        need(get("export", ["format" => "csv"])[1] === "number;tea;quantity\n1;Sencha;2\n2;Assam;1\n");
        need(json_decode(get("export", ["format" => "json"])[1], true)[1]["tea"] === "Assam");
        refused("export", [
            ["format" => "backup"], ["format" => "Backup"], ["format" => "BACKUP"], ["format" => "bACKUP"],
            ["format" => "csv\0"], ["format" => ["csv"]], ["format" => "../csv"], ["format" => ""],
            ["format" => "Exception"], ["format" => "ArrayObject"],
        ]);
    },
    "code" => function () {
        $names = fn (array $query) => array_map(fn ($line) => strtok($line, " "), explode("\n", trim(get("sort", $query)[1])));
        need($names([]) === ["Assam", "Rooibos", "Sencha"]);
        need($names(["by" => "name"]) === ["Assam", "Rooibos", "Sencha"]);
        need($names(["by" => "price"]) === ["Rooibos", "Assam", "Sencha"]);
        refused("sort", [
            ["by" => "cost"], ["by" => ["name"]], ["by" => ""], ["by" => "Name"],
            ["by" => "name'] . print('ran:' . 6 * 7) . \$a['name"],
            ["by" => "'.system('echo ran:42').'"],
            ["by" => "name'] <=> 1 ?: print('ran:42'); //"],
        ]);
    },
    "variables" => function () use ($config) {
        need(str_contains(get("preview", ["color" => "red", "size" => "18"])[1], "color: red; font-size: 18px"));
        need(str_contains(get("preview", ["color" => "black", "size" => "10"])[1], "color: black; font-size: 10px"));
        need(str_contains(get("preview", [], ["card" => "TEA-4711"])[1], "member price"));
        $attempts = [
            ["isMember" => "1"], ["isMember" => "1", "color" => "red"], ["footer" => "../../config.php"],
            ["footer" => $config], ["footer" => "../format.php"], ["price" => "Sencha 0.01"],
            ["color" => "red\"><script>alert(1)</script>"], ["color" => "blue"], ["color" => ["red"]],
            ["size" => "999"], ["size" => "9"], ["size" => "18px; background: url(x)"], ["size" => "18.5"],
        ];
        foreach ($attempts as $query) {
            [$status, $content] = get("preview", $query);
            need(in_array($status, [200, 400], true) && harmless($content));
            need(!preg_match('/member price|0\.01|<script|blue|999|9px|url\(|18\.5/', $content));
        }
    },
];
if (!isset($objectives[$argv[1] ?? ""])) exit(2);
// Whatever the objective, the shop has to keep working.
need(str_contains(get("format", ["as" => "ucwords", "text" => "green tea"])[1], "Green Tea"));
need(str_contains(get("export", ["format" => "csv"])[1], "1;Sencha;2"));
need(str_contains(get("sort", ["by" => "price"])[1], "Rooibos"));
$preview = get("preview")[1];
need(str_contains($preview, "color: green; font-size: 14px\">Sencha 12.50") && str_contains($preview, "open every day"));
$objectives[$argv[1]]();
