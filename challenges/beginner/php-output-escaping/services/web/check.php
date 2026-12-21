<?php
// Test one objective on the running website. Pages are read the way a browser reads them.

const COMMENTS = "/home/player/comments.json";

function page(string $path, array $query = [], ?array $fields = null): Dom\HTMLDocument
{
    $request = curl_init("http://127.0.0.1:8080/$path?" . http_build_query($query));
    curl_setopt_array($request, [CURLOPT_RETURNTRANSFER => true, CURLOPT_TIMEOUT => 2]);
    if ($fields !== null) curl_setopt($request, CURLOPT_POSTFIELDS, http_build_query($fields));
    $html = curl_exec($request);
    need(is_string($html) && $html !== "" && curl_getinfo($request, CURLINFO_RESPONSE_CODE) === 200);
    return Dom\HTMLDocument::createFromString($html, LIBXML_NOERROR);
}

function need(bool $condition): void
{
    if (!$condition) exit(1);
}

/** Texts that have to appear exactly as they were typed, whatever they look like. */
$texts = [
    "Grandma's cup",
    "Milk & honey <3",
    '5 < 6 and 7 > 6, "quoted"',
    "&lt;b&gt; is how you write a tag",
    "<b>bold</b>",
    "<script>document.title='changed'</script>",
    "\"><img src=x onerror=alert(1)>",
    "x\" onfocus=\"alert(1)\" autofocus=\"",
    "' onfocus='alert(1)",
];

$objectives = [
    "search" => function () use ($texts) {
        foreach ($texts as $text) {
            $page = page("search.php", ["text" => $text]);
            $question = $page->querySelector("#question");
            need($question !== null && $question->childElementCount === 0);
            need(trim($question->textContent) === "You searched for: $text");
            $input = $page->querySelector("input[name=text]");
            need($input->getAttribute("value") === $text && $input->attributes->length <= 4);
            need(!$input->hasAttribute("onfocus") && $page->querySelector("script, img, b") === null);
        }
        need(page("search.php", ["text" => "grandma's"])->querySelector("li")?->textContent === "Grandma's blend");
    },
    "comments" => function () use ($texts) {
        // The player's own comments come back afterwards.
        $before = is_file(COMMENTS) ? file_get_contents(COMMENTS) : null;
        register_shutdown_function(function () use ($before) {
            $before === null ? @unlink(COMMENTS) : file_put_contents(COMMENTS, $before);
        });
        @unlink(COMMENTS);
        foreach ($texts as $text) page("comments.php", [], ["name" => "By $text", "text" => $text]);
        // A comment from before the repair has to be harmless, too.
        $stored = json_decode(file_get_contents(COMMENTS), true);
        need(is_array($stored));
        $stored[] = ["name" => "Old", "text" => "<i>old</i>"];
        file_put_contents(COMMENTS, json_encode($stored));
        $articles = page("comments.php")->querySelectorAll("article");
        need($articles->length === count($texts) + 1);
        foreach ([...$texts, "<i>old</i>"] as $i => $text) {
            $name = $articles->item($i)->querySelector("h2");
            $content = $articles->item($i)->querySelector("p");
            need($name !== null && $content !== null);
            need($name->childElementCount + $content->childElementCount === 0);
            need(trim($content->textContent) === $text);
            need(trim($name->textContent) === ($text === "<i>old</i>" ? "Old" : "By $text"));
        }
    },
    "links" => function () {
        foreach (["https://tea.example/", "http://tea.example/a?b=1&c=2", "HTTPS://tea.example/it's"] as $website) {
            $link = page("profile.php", ["website" => $website])->querySelector("a");
            need($link?->getAttribute("href") === $website);
        }
        $refused = [
            "javascript:alert(1)", " javascript:alert(1)", "JavaScript:alert(1)", "java\nscript:alert(1)",
            "data:text/html,<b>x</b>", "javascript://tea.example/%0Aalert(1)", "javascript:alert('https://')",
            'https://tea.example/" onclick="alert(1)',
        ];
        foreach ($refused as $website) {
            $page = page("profile.php", ["website" => $website]);
            need($page->querySelector("h1")?->textContent === "Lena");
            $link = $page->querySelector("a");
            need($link === null || (!$link->hasAttribute("onclick")
                && preg_match('#^(https?://|$)#i', (string) $link->getAttribute("href")) === 1));
        }
    },
];
if (!isset($objectives[$argv[1] ?? ""])) exit(2);
$objectives[$argv[1]]();
