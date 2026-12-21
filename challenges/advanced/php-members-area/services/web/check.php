<?php
// Test one objective on the running application. Every check uses new members, so that it
// can be repeated.

const URL = "http://127.0.0.1:8080";
const PICTURE = "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNk+M9QDwADhgGAWjR9awAAAABJRU5ErkJggg==";

/** A browser with its own cookies. */
class Browser
{
    public int $status = 0;
    public array $cookies = [];

    public function get(string $path): string
    {
        return $this->send($path, []);
    }

    public function post(string $path, array $fields): string
    {
        return $this->send($path, [CURLOPT_POST => true, CURLOPT_POSTFIELDS => $fields]);
    }

    private function send(string $path, array $options): string
    {
        $cookies = [];
        foreach ($this->cookies as $name => $value) $cookies[] = "$name=$value";
        $request = curl_init(URL . $path);
        curl_setopt_array($request, $options + [
            CURLOPT_RETURNTRANSFER => true,
            CURLOPT_TIMEOUT => 3,
            CURLOPT_PATH_AS_IS => true,
            CURLOPT_COOKIE => implode("; ", $cookies),
            CURLOPT_HEADERFUNCTION => function ($request, $line) {
                if (preg_match('/^Set-Cookie: ([^=]+)=([^;\r\n]*)/i', $line, $match)) {
                    $this->cookies[$match[1]] = $match[2];
                    // This is how PHP tells a browser to forget a cookie.
                    if (in_array($match[2], ["", "deleted"], true)) unset($this->cookies[$match[1]]);
                }
                return strlen($line);
            },
        ]);
        $body = curl_exec($request);
        $this->status = curl_getinfo($request, CURLINFO_RESPONSE_CODE);
        return $body === false ? "" : $body;
    }

    public function signIn(string $name, string $password): bool
    {
        $page = $this->post("/login.php", ["name" => $name, "password" => $password]);
        return $this->status === 200 && str_contains($page, "Signed in as $name");
    }

    public function isSignedIn(): bool
    {
        return str_contains($this->get("/email.php"), "Current address");
    }
}

function need(bool $condition): void
{
    if (!$condition) exit(1);
}

$db = new PDO("sqlite:/home/player/members.sqlite");
$db->setAttribute(PDO::ATTR_ERRMODE, PDO::ERRMODE_EXCEPTION);
$name = "check" . bin2hex(random_bytes(6));
register_shutdown_function(function () use ($db, $name) {
    $db->prepare("DELETE FROM members WHERE name LIKE ?")->execute(["$name%"]);
});

/** Add a member the way they were stored until now. */
$add = function (string $member) use ($db): void {
    $db->prepare("INSERT INTO members VALUES (?, ?, ?)")
        ->execute([$member, md5("quiet-harbour"), "$member@club.example"]);
};
$column = function (string $column, string $member) use ($db): string {
    $statement = $db->prepare("SELECT $column FROM members WHERE name = ?");
    $statement->execute([$member]);
    return (string) $statement->fetchColumn();
};

$objectives = [
    "password-storage" => function () use ($name, $add, $column) {
        $isModern = fn (string $hash) => !in_array(password_get_info($hash)["algoName"], ["unknown", ""], true)
            && password_verify("quiet-harbour", $hash);
        $browser = new Browser();
        $browser->post("/register.php", ["name" => "{$name}n", "password" => "quiet-harbour"]);
        need($browser->status === 200 && $isModern($column("password", "{$name}n")));
        need($browser->signIn("{$name}n", "quiet-harbour"));

        // A member from before. A failed attempt must change nothing.
        $add($name);
        need(!(new Browser())->signIn($name, "wrong"));
        need($column("password", $name) === md5("quiet-harbour"));
        need(!(new Browser())->signIn($name, md5("quiet-harbour")));
        need((new Browser())->signIn($name, "quiet-harbour"));
        need($isModern($column("password", $name)));
        need((new Browser())->signIn($name, "quiet-harbour"));
        need(!(new Browser())->signIn($name, "wrong"));
    },
    "session-numbers" => function () use ($name, $add) {
        $add($name);
        // An attacker visits first, and gives the number of that session to the victim.
        foreach ([null, "chosenbytheattacker" . bin2hex(random_bytes(6))] as $number) {
            $attacker = new Browser();
            if ($number === null) {
                $attacker->get("/email.php");
            } else {
                $attacker->cookies["PHPSESSID"] = $number;
            }
            $victim = new Browser();
            $victim->cookies = $attacker->cookies;
            need($victim->signIn($name, "quiet-harbour") && $victim->isSignedIn());
            need(!$attacker->isSignedIn());
        }
        // After signing out, a copy of the number must be worthless.
        $copy = new Browser();
        $copy->cookies = $victim->cookies;
        $victim->get("/logout.php");
        need($victim->status === 200 && !$copy->isSignedIn() && !$victim->isSignedIn());
    },
    "forged-requests" => function () use ($name, $add, $column) {
        $token = function (Browser $browser): string {
            $page = $browser->get("/email.php");
            need(preg_match_all('/<input\b[^>]*>/i', $page, $inputs) > 0);
            foreach ($inputs[0] as $input) {
                if (preg_match('/\bname=["\']?token["\' >]/i', $input)
                    && preg_match('/\bvalue=(["\'])(.*?)\1/i', $input, $value)) {
                    return html_entity_decode($value[2]);
                }
            }
            exit(1);
        };
        $add($name);
        $add("{$name}b");
        $member = new Browser();
        $other = new Browser();
        need($member->signIn($name, "quiet-harbour") && $other->signIn("{$name}b", "quiet-harbour"));
        $foreign = $token($other);
        need(strlen($foreign) >= 16);

        foreach ([[], ["token" => ""], ["token" => "wrong"], ["token" => $foreign]] as $fields) {
            // Once before the form was opened, and once after it.
            foreach ([1, 2] as $_) {
                $member->post("/email.php", $fields + ["email" => "attacker@evil.example"]);
                need($member->status === 403);
                need($column("email", $name) === "$name@club.example");
                $token($member);
            }
        }
        $own = $token($member);
        need($own !== $foreign);
        $member->post("/email.php", ["token" => $own, "email" => "new@club.example"]);
        need($member->status === 200 && $column("email", $name) === "new@club.example");
    },
    "uploads" => function () use ($name, $add) {
        $add($name);
        $browser = new Browser();
        need($browser->signIn($name, "quiet-harbour"));
        $saved = [];
        register_shutdown_function(function () use (&$saved, $name) {
            foreach ($saved as $path) @unlink("/home/player/app" . $path);
            foreach (glob("/home/player/app/uploads/$name*") as $file) @unlink($file);
        });
        $upload = function (string $content, string $file) use ($browser, &$saved): ?string {
            $picture = new CURLStringFile($content, $file, "image/png");
            $page = $browser->post("/upload.php", ["picture" => $picture]);
            if ($browser->status === 200 && preg_match('#Saved as (/uploads/[A-Za-z0-9._-]+)#', $page, $match)) {
                $saved[] = $match[1];
                return $match[1];
            }
            // Refusing means an error, and not only another text.
            need($browser->status >= 400 && $browser->status < 500);
            return null;
        };
        $png = base64_decode(PICTURE);

        // Two members can both have a picture with the same name.
        $first = $upload($png, "$name.png");
        $second = $upload($png . "2", "$name.png");
        need($first !== null && $second !== null && $first !== $second);
        need($browser->get($first) === $png && $browser->get($second) === $png . "2");

        need($upload("<?php echo 6 * 7;", "$name.png") === null);
        // A real picture that also contains a program.
        $program = $png . '<?php echo "ran:" . 6 * 7;';
        foreach (["$name.php", "$name.png.php", "$name.phtml"] as $file) {
            $path = $upload($program, $file);
            need($path === null || (str_ends_with($path, ".png") && $browser->get($path) === $program));
            need(!str_contains($browser->get("/uploads/$file"), "ran:42"));
        }
    },
    "cookie-content" => function () use ($name) {
        $design = function (Browser $browser, string $expected): bool {
            $page = $browser->get("/design.php");
            return $browser->status === 200 && str_contains($page, "Design: $expected<");
        };
        need($design(new Browser(), "light"));
        foreach (["dark", "light"] as $choice) {
            $browser = new Browser();
            $browser->get("/design.php?design=$choice");
            need($design($browser, $choice));
        }
        $browser = new Browser();
        $browser->get("/design.php?design=purple");
        need($design($browser, "light"));

        // The other pages still need the class, so removing it is not a solution.
        need(str_contains((new Browser())->get("/report.php"), "members"));

        $file = "/tmp/$name";
        register_shutdown_function(fn () => @unlink($file));
        $object = 'O:6:"Report":2:{s:4:"file";s:' . strlen($file) . ':"' . $file . '";s:4:"text";s:4:"made";}';
        foreach ([$object, 'a:1:{s:6:"design";' . $object . '}'] as $data) {
            foreach ([base64_encode($data), rawurlencode($data), rawurlencode(base64_encode($data))] as $cookie) {
                $browser->cookies["choice"] = $cookie;
                need($design($browser, "light"));
                need(!file_exists($file));
            }
        }
        foreach (["", "nonsense", "bnVsbA", "WyJhIl0", "eyJkZXNpZ24iOnsiYSI6MX19"] as $cookie) {
            $browser->cookies["choice"] = $cookie;
            need($design($browser, "light"));
        }
    },
];

if (!isset($objectives[$argv[1] ?? ""])) exit(2);
// Whatever the objective, the club has to keep working.
need(str_contains((new Browser())->get("/"), "The tea club"));
$objectives[$argv[1]]();
exit(0);
